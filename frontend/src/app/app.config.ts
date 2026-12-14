import {
  ApplicationConfig,
  provideBrowserGlobalErrorListeners,
  provideZonelessChangeDetection,
  provideAppInitializer,
  inject,
} from '@angular/core';
import { provideHttpClient, withFetch, withInterceptors } from '@angular/common/http';
import { provideRouter, withInMemoryScrolling } from '@angular/router';

import { routes } from './app.routes';
import { provideClientHydration, withEventReplay } from '@angular/platform-browser';

import { provideLearningPath } from 'spacesuite-learning-path-vis-lib';
import { StorageService } from './services/storage.service';
import { CAREER_ROUTE_DATA } from './static/data';
import { AuthService } from './services/auth.service';
import { lastValueFrom } from 'rxjs';
import { authInterceptor } from './interceptors/auth.interceptor';
import { csrfInterceptor } from './interceptors/csr.interceptor';
import { authRefreshInterceptor } from './interceptors/refresh.interceptor';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideZonelessChangeDetection(),
    provideRouter(
      routes,
      withInMemoryScrolling({
        scrollPositionRestoration: 'top',
        anchorScrolling: 'enabled',
      }),
    ),
    provideClientHydration(withEventReplay()),
    provideHttpClient(withInterceptors([authInterceptor, authRefreshInterceptor, csrfInterceptor])),
    provideLearningPath({
      theme: {
        accentColor: '#a78bfa', // ← brand color
        accentColor2: '#f472b6', // ← Optional: gradient end,
        vars: {
          '--lp-accent-text': '#3b3b3b',
        },
      },
      cardWidth: 300,
      arrowWidth: 44,
      showEyeBallPanel: false,
      showThemeSelector: false,
      showStatsPanel: true,
      showDescriptionPanel: true,
      showDetailPanel: true,
      showDuration: true,
      showObjectives: true,
      showBloomLevels: true,
      autoScrollToInProgress: true,
      trackLabel: 'Course Track',
      eyebrowLabel: 'Learning Path',
      objectivesTitle: 'Learning Objectives',
      conceptsTitle: 'Knowledge suggested',
      skillsTitle: 'Knowledge offered',
    }),
    provideAppInitializer(async () => {
      const storage = inject(StorageService);
      storage.setRoutesData(CAREER_ROUTE_DATA);

      const auth = inject(AuthService);
      await lastValueFrom(auth.initialiseSession());
    }),
  ],
};
