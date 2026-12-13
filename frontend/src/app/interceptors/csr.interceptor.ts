import { HttpInterceptorFn } from '@angular/common/http';

// True only in a real browser tab. During Angular Universal / SSR, this
// interceptor runs on the server too (Node has neither window nor
// document), and there's no cookie jar or forged-cross-site-request risk
// to defend against there anyway -- the server is making a same-process
// call, not a browser sending a credentialed request.
const isBrowser = typeof window !== 'undefined' && typeof document !== 'undefined';

function readCookie(name: string): string | null {
  if (!isBrowser) {
    return null;
  }
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
  return match ? decodeURIComponent(match[1]) : null;
}

const MUTATING_METHODS = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);

/**
 * Flask-JWT-Extended's cookie mode sets two separate, non-httpOnly CSRF
 * cookies: csrf_access_token (paired with the access_token cookie, used by
 * every @jwt_required() route) and csrf_refresh_token (paired with the
 * refresh_token cookie, only relevant on /auth/refresh). This interceptor
 * picks the matching one and echoes it back as X-CSRF-Token so the
 * library's built-in double-submit check (JWT_COOKIE_CSRF_PROTECT) can
 * verify it.
 *
 * Auth endpoints (login/callback/token/refresh/logout) live under /auth,
 * while data-serving endpoints (courses, etc.) live under /api -- both need
 * the CSRF header on mutating calls since @jwt_required() applies to both.
 *
 * req.url may be a bare relative path or a full absolute URL depending on
 * how the calling service builds it -- e.g. a shared ApiService that
 * prefixes every call with a configured base URL. Parsing it with the URL
 * constructor and checking .pathname (rather than req.url.startsWith(...))
 * means this still matches correctly either way.
 */
export const csrfInterceptor: HttpInterceptorFn = (req, next) => {
  if (!isBrowser) {
    return next(req);
  }

  const path = new URL(req.url, window.location.origin).pathname;
  const isProtectedRequest = path.includes('/auth/') || path.includes('/api/');
  const isMutating = MUTATING_METHODS.has(req.method.toUpperCase());

  if (!isProtectedRequest || !isMutating) {
    return next(req);
  }

  const isRefreshCall = path.includes('/auth/refresh');
  const cookieName = isRefreshCall ? 'csrf_refresh_token' : 'csrf_access_token';
  const csrfToken = readCookie(cookieName);

  if (!csrfToken) {
    return next(req);
  }

  return next(req.clone({ setHeaders: { 'X-CSRF-Token': csrfToken } }));
};
