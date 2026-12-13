import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { AuthService } from '../services/auth.service';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const router = inject(Router);
  const auth = inject(AuthService);

  const authReq = req.clone({ withCredentials: true });

  return next(authReq).pipe(
    catchError((error) => {
      const isAuthEndpoint =
        req.url.includes('/login') || req.url.includes('/logout') || req.url.includes('/profile');

      if (error.status === 401 && !isAuthEndpoint) {
        router.navigate(['/login']);
      }

      return throwError(() => error);
    }),
  );
};
