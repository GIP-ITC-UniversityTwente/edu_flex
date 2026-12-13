import { ChangeDetectionStrategy, Component, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

/**
 * Route target for Flask's post-consent redirect:
 *   {frontendUrl}/auth/callback?code=<one_time_code>
 * or
 *   {frontendUrl}/auth/callback?error=<message>
 */
@Component({
  selector: 'app-auth-callback',
  standalone: true,
  imports: [CommonModule, RouterLink],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div class="text-center">
        @if (failed()) {
          <p class="text-sm text-red-600">{{ failed() }}</p>
          <a routerLink="/login" class="mt-4 inline-block text-sm text-blue-600 hover:underline">
            Back to sign in
          </a>
        } @else {
          <svg class="mx-auto h-6 w-6 animate-spin text-gray-400" viewBox="0 0 24 24" fill="none">
            <circle
              class="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              stroke-width="4"
            ></circle>
            <path
              class="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
            ></path>
          </svg>
          <p class="mt-3 text-sm text-gray-500">Finishing sign in…</p>
        }
      </div>
    </div>
  `,
})
export class AuthCallbackComponent implements OnInit {
  readonly failed = signal<string | null>(null);

  constructor(
    private readonly route: ActivatedRoute,
    private readonly router: Router,
    private readonly auth: AuthService,
  ) {}

  async ngOnInit(): Promise<void> {
    const params = this.route.snapshot.queryParamMap;
    const providerError = params.get('error');
    const authorized = params.get('authorized');

    if (providerError) {
      this.failed.set('Sign in was cancelled or denied.');
      return;
    }

    if (!authorized) {
      this.failed.set('Login failed.');
      return;
    }

    try {
      await this.auth.getProfile();
      this.router.navigateByUrl('/');
    } catch {
      this.failed.set('We could not complete sign in. Please try again.');
    }
  }
}
