import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { BehaviorSubject, catchError, filter, from, switchMap, take, throwError } from 'rxjs';
import { AuthService } from '../services/auth.service';

// True only in a real browser tab -- same reasoning as csrf.interceptor.ts.
// This interceptor also runs during Angular Universal / SSR, where there's
// no window and no point attempting a refresh anyway.
const isBrowser = typeof window !== 'undefined' && typeof document !== 'undefined';

// Module-level (not per-injector) so concurrent 401s from different
// components share a single in-flight refresh instead of each firing its
// own POST /auth/refresh.
let isRefreshing = false;
const refreshResult$ = new BehaviorSubject<boolean | null>(null);

function pathOf(url: string): string {
  const base = isBrowser ? window.location.origin : 'http://ssr-placeholder.local';
  return new URL(url, base).pathname;
}

/**
 * Endpoints where a 401 should never trigger a refresh attempt -- either
 * because they ARE the refresh/login/logout flow itself (avoiding infinite
 * recursion) or because a 401 there doesn't mean "your access token expired,"
 * it means "you were never logged in to begin with."
 */
function isExemptFromRefresh(path: string): boolean {
  return (
    path.startsWith('/auth/refresh') ||
    path.startsWith('/auth/logout') ||
    path.startsWith('/auth/token') ||
    /^\/auth\/[^/]+\/(login|callback)$/.test(path)
  );
}

/**
 * The `msg` of a 401 body. A request sent with `responseType: 'text'` (the
 * streamed /generate, F36) gets the body as a JSON string rather than an
 * object, so a string is parsed first; anything else gives undefined.
 */
function errorReason(body: unknown): string | undefined {
  if (typeof body === 'string') {
    try {
      body = JSON.parse(body);
    } catch {
      return undefined;
    }
  }
  const msg = (body as { msg?: unknown } | null)?.msg;
  return typeof msg === 'string' ? msg : undefined;
}

/**
 * Handles an expired access token transparently: on a 401 whose body says
 * {"msg": "Token has expired"} (Flask-JWT-Extended's default expired-token
 * reply; "Session expired" is also accepted), silently calls POST /auth/refresh and retries the
 * original request once the new access_token cookie is in place. Any other
 * 401 ("Not authenticated", "Invalid session", or a 401 from an auth
 * endpoint itself) is passed straight through -- retrying those would just
 * loop, since they don't mean "expired," they mean "not a valid session at
 * all."
 *
 * Must be registered BEFORE csrfInterceptor in withInterceptors([...]) so
 * that when this interceptor retries a request via next(req), it still
 * flows through csrfInterceptor and picks up the fresh CSRF cookie that
 * /auth/refresh just set.
 */
export const authRefreshInterceptor: HttpInterceptorFn = (req, next) => {
  const authService = inject(AuthService);
  const router = inject(Router);
  if (!isBrowser) {
    return next(req);
  }

  const path = pathOf(req.url);

  return next(req).pipe(
    catchError((error: unknown) => {
      if (
        !(error instanceof HttpErrorResponse) ||
        error.status !== 401 ||
        isExemptFromRefresh(path)
      ) {
        return throwError(() => error);
      }

      const reason = errorReason(error.error);

      if (reason !== 'Session expired' && reason !== 'Token has expired') {
        // No session / invalid session -- nothing a refresh can fix.
        authService._session$.next(false);
        return throwError(() => error);
      }

      if (!isRefreshing) {
        isRefreshing = true;
        refreshResult$.next(null);

        return from(authService.refreshSession()).pipe(
          switchMap((user) => {
            isRefreshing = false;
            refreshResult$.next(!!user);

            if (!user) {
              router.navigateByUrl('/login');
              return throwError(() => error);
            }

            return next(req); // retry the original request now that the cookie is fresh
          }),
          catchError((refreshError) => {
            isRefreshing = false;
            refreshResult$.next(false);
            router.navigateByUrl('/login');
            return throwError(() => refreshError);
          }),
        );
      }

      // A refresh triggered by another request is already in flight --
      // wait for it instead of firing a second POST /auth/refresh.
      return refreshResult$.pipe(
        filter((result) => result !== null),
        take(1),
        switchMap((succeeded) => (succeeded ? next(req) : throwError(() => error))),
      );
    }),
  );
};
