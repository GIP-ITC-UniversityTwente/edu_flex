import { provideZonelessChangeDetection } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { Router } from '@angular/router';

import { authInterceptor } from './auth.interceptor';
import { csrfInterceptor } from './csr.interceptor';
import { authRefreshInterceptor } from './refresh.interceptor';

const STREAM = '/api/v1/generate/stream';
const isRefresh = (r: { url: string }) => r.url.endsWith('/auth/refresh');
const UNAUTHORIZED = { status: 401, statusText: 'Unauthorized' };

/** The app's interceptor chain (app.config.ts) on an expired access token (F36). */
describe('authRefreshInterceptor', () => {
  let http: HttpClient;
  let backend: HttpTestingController;
  let navigated: unknown[];

  beforeEach(() => {
    navigated = [];
    TestBed.configureTestingModule({
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(withInterceptors([authInterceptor, authRefreshInterceptor, csrfInterceptor])),
        provideHttpClientTesting(),
        {
          provide: Router,
          useValue: {
            navigate: (commands: unknown) => navigated.push(commands),
            navigateByUrl: (url: unknown) => navigated.push(url),
          },
        },
      ],
    });
    http = TestBed.inject(HttpClient);
    backend = TestBed.inject(HttpTestingController);
  });

  afterEach(() => backend.verify());

  /** POST like ApiService.postStream (text) or ApiService.post (json); returns what the caller got. */
  function send(responseType: 'text' | 'json') {
    const seen: { value?: unknown; error?: unknown } = {};
    http
      .post(STREAM, {}, { responseType: responseType as 'json' })
      .subscribe({ next: (v) => (seen.value = v), error: (e) => (seen.error = e) });
    return seen;
  }

  for (const responseType of ['text', 'json'] as const) {
    it(`refreshes and retries a ${responseType} request whose token has expired`, async () => {
      const seen = send(responseType);
      const expired = { msg: 'Token has expired' };
      backend
        .expectOne(STREAM)
        .flush(responseType === 'text' ? JSON.stringify(expired) : expired, UNAUTHORIZED);

      // refreshSession awaits the refresh call, so let its promise settle before the retry
      backend.expectOne(isRefresh).flush({ user: { id: 'u1', email: 'u1@example.org', name: 'U' } });
      await Promise.resolve();
      await Promise.resolve();

      const retried = responseType === 'text' ? '{"type": "result"}' : { ok: true };
      backend.expectOne(STREAM).flush(retried);

      expect(seen.value).toEqual(retried);
      expect(seen.error).toBeUndefined();
      expect(navigated).toEqual([]);
    });
  }

  it('does not refresh a text request that has no login at all', () => {
    const seen = send('text');
    backend.expectOne(STREAM).flush(JSON.stringify({ msg: 'Missing cookie "access_token_cookie"' }), UNAUTHORIZED);

    backend.expectNone(isRefresh);
    expect(seen.error).toBeDefined();
    expect(navigated).toEqual([['/login']]);
  });

  it('treats a 401 text body that is not JSON as no login, without throwing', () => {
    const seen = send('text');
    backend.expectOne(STREAM).flush('Unauthorized', UNAUTHORIZED);

    backend.expectNone(isRefresh);
    expect(seen.error).toBeDefined();
    expect(navigated).toEqual([['/login']]);
  });
});
