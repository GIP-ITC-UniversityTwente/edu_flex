import {
  ChangeDetectionStrategy,
  Component,
  computed,
  signal,
  inject,
  OnInit,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';

import { AuthProvider, AuthService } from '../../services/auth.service';
import { ActivatedRoute, Router } from '@angular/router';
import { ToastService } from '../../components/toast/toast.service';
import { apiErrorMessage } from '../../utils/utils';

interface ProviderConfig {
  id: AuthProvider;
  label: string;
  bg: string;
  textColor: string;
  border: string;
}

@Component({
  selector: 'app-login',
  imports: [CommonModule, ReactiveFormsModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './login.html',
  styleUrl: './login.scss',
})
export class LoginComponent implements OnInit {
  private readonly auth = inject(AuthService);
  private fb = inject(FormBuilder);
  private router = inject(Router);
  readonly route = inject(ActivatedRoute);
  readonly toast = inject(ToastService);

  readonly errorMessage = signal<string | null>(null);

  readonly providers: ProviderConfig[] = [
    {
      id: 'google',
      label: 'Continue with Google',
      bg: 'bg-white hover:bg-gray-50',
      textColor: 'text-gray-700',
      border: 'border border-gray-300',
    },
    {
      id: 'linkedin',
      label: 'Continue with LinkedIn',
      bg: 'bg-[#0A66C2] hover:bg-[#0958ab]',
      textColor: 'text-white',
      border: 'border border-transparent',
    },
    {
      id: 'github',
      label: 'Continue with GitHub',
      bg: 'bg-gray-900 hover:bg-black',
      textColor: 'text-white',
      border: 'border border-transparent',
    },
  ];

  readonly isAuthenticating = this.auth.isAuthenticating;
  readonly activeProvider = this.auth.activeProvider;

  readonly disableAll = computed(() => this.isAuthenticating());

  private returnUrl: string = '/';

  loading = signal(false);
  loginForm: FormGroup = this.fb.group({
    email: ['', Validators.required],
    password: ['', Validators.required],
  });

  ngOnInit(): void {
    const raw = this.route.snapshot.queryParamMap.get('returnUrl');
    this.returnUrl = raw ?? '/';

    if (this.auth.isLoggedInSnapshot()) {
      this.router.navigateByUrl(this.returnUrl);
      return;
    }
  }

  onSignIn(provider: AuthProvider): void {
    this.errorMessage.set(null);
    try {
      this.auth.signInWith(provider, this.returnUrl);
    } catch {
      this.errorMessage.set('We could not start sign in. Please try again.');
    }
  }

  onSubmit(event: MouseEvent): void {
    event.stopPropagation();
    if (this.loginForm.valid) {
      this.auth.formLogin(this.loginForm.value, this.returnUrl).subscribe({
        next: (response) => {
          console.log(response);
          this.toast.success('Login successful');
          this.router.navigateByUrl(this.returnUrl);
          this.isAuthenticating.set(false);
        },
        error: (error) => {
          console.log(error);
          // 429 (5 per minute, 50 per hour per IP) says how long to wait.
          this.toast.error(apiErrorMessage(error, 'Login failed. Please try again.'));
          this.isAuthenticating.set(false);
        },
      });
    }
  }

  isLoading(provider: AuthProvider): boolean {
    return this.isAuthenticating() && this.activeProvider() === provider;
  }
}
