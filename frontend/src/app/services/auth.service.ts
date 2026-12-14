import { inject, Inject, Injectable, PLATFORM_ID, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import {
  BehaviorSubject,
  catchError,
  filter,
  firstValueFrom,
  map,
  Observable,
  of,
  shareReplay,
  take,
  tap,
} from 'rxjs';
import { isPlatformBrowser } from '@angular/common';
import { Router } from '@angular/router';
import { LoginRequest, User } from '../models';
import { environment } from '../../environments/environment';

export type AuthProvider = 'google' | 'linkedin' | 'github';

/**
 * Handles redirect based SSO against a Flask backend.
 *
 * Flask endpoints used:
 *   GET  /api/auth/<provider>/login     -> redirects the browser to the provider's OAuth consent screen
 *   GET  /api/auth/<provider>/callback  -> provider redirects here after consent; Flask sets the session
 *                                          cookies and redirects the browser back to {frontendUrl}/auth/callback
 *   GET  /api/auth/profile              -> the logged-in user (with is_admin)
 *   POST /api/auth/refresh              -> rotates the session cookies
 */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private isBrowser: boolean;

  private readonly apiBaseUrl = environment.apiUrl;

  isAuthenticating = signal(false);
  readonly activeProvider = signal<AuthProvider | null>(null);
  readonly _session$ = new BehaviorSubject<User | null | false>(null);

  private redirectUrl: string | null = null;
  isLoggedIn = signal<boolean | null>(null);

  readonly currentUser$: Observable<User | null> = this._session$.pipe(
    map((s) => (s === false ? null : s)),
  );

  constructor(
    @Inject(PLATFORM_ID) platformId: object,
    private router: Router,
  ) {
    this.isBrowser = isPlatformBrowser(platformId);
  }

  /**
   * Kicks off the SSO flow by doing a full page redirect to the Flask login route.
   * A full redirect (not an XHR) is required because the provider's consent
   * screen cannot be rendered inside a fetch/XHR call.
   */
  signInWith(provider: AuthProvider, returnUrl?: string): void {
    this.isAuthenticating.set(true);
    this.activeProvider.set(provider);

    const returnTo = returnUrl ?? encodeURIComponent(window.location.origin + '/auth/callback');
    window.location.href = `${this.apiBaseUrl}/auth/${provider}/login?return_to=${returnTo}`;
  }

  async getProfile(): Promise<User | false> {
    const response = await firstValueFrom(this._init$);

    return response;
  }

  initialiseSession(): Observable<User | false> {
    if (this.isBrowser) return this._init$;
    return of(false as const);
  }

  isAuthenticated(): Observable<boolean> {
    if (this.isBrowser)
      return this._session$.pipe(
        filter((state): state is User | false => state !== null),
        take(1),
        map((state) => state !== false),
      );
    return of(false as const);
  }

  setRedirectUrl(url: string) {
    this.redirectUrl = url;
  }

  formLogin(credentials: LoginRequest, redirectUrl?: string): Observable<User> {
    this.isAuthenticating.set(true);
    if (redirectUrl) this.setRedirectUrl(redirectUrl);
    const returnTo = redirectUrl ?? encodeURIComponent(window.location.origin + '/auth/callback');
    return this.http
      .post<User>(`${this.apiBaseUrl}/auth/login?return_to=${returnTo}`, credentials)
      .pipe(
        tap((user) => {
          this.isLoggedIn.set(true);
          this._session$.next(user);
          this.isAuthenticating.set(false);
        }),
      );
  }

  isLoggedInSnapshot(): boolean {
    if (this.isBrowser) {
      return this._session$.getValue() !== false && this._session$.getValue() !== null;
    }
    return false;
  }

  private readonly _init$: Observable<User | false> = this.http
    .get<User>(`${this.apiBaseUrl}/auth/profile`, { withCredentials: true })
    .pipe(
      tap((profile) => {
        this.isLoggedIn.set(true);
        this._session$.next(profile);
      }),
      catchError(() => {
        this._session$.next(false);
        this.isLoggedIn.set(false);
        return of(false as const);
      }),
      shareReplay(1),
    );

  /** Rotates the session cookies using the refresh cookie. The CSRF header is added by the interceptor. */
  async refreshSession(): Promise<User | null> {
    try {
      const response = await firstValueFrom(
        this.http.post<{ user: User }>(
          `${this.apiBaseUrl}/auth/refresh`,
          {},
          { withCredentials: true },
        ),
      );
      this._session$.next(response.user);
      this.isLoggedIn.set(true);
      return response.user;
    } catch {
      this._session$.next(false);
      this.isLoggedIn.set(false);
      return null;
    }
  }

  logout(): void {
    if (!this.isBrowser) return;

    this.http.post<void>(`${this.apiBaseUrl}/auth/logout`, {}).subscribe({
      complete: () => {
        this._session$.next(false);
        this.isLoggedIn.set(false);
        this.router.navigate(['/']);
      },
    });
  }
}
