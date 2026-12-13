import { inject } from '@angular/core';
import { AuthService } from '../services/auth.service';
import { lastValueFrom } from 'rxjs';

export const authResolver = async () => {
  const auth = inject(AuthService);

  // Wait for auth status to be known
  return lastValueFrom(auth.initialiseSession());
};
