import { Routes } from '@angular/router';

import { MainLayout } from './layouts/main-layout/main-layout';
import { authGuard } from './guards/auth.guard';

export const routes: Routes = [
  {
    path: '',
    component: MainLayout,
    children: [
      {
        path: '',
        loadComponent: () => import('./pages/home/home').then((m) => m.HomePage),
        pathMatch: 'full',
      },
      {
        path: 'login',
        loadComponent: () => import('./pages/login/login').then((m) => m.LoginComponent),
        pathMatch: 'full',
      },
      {
        path: 'auth/callback',
        loadComponent: () => import('./pages/login/callback').then((m) => m.AuthCallbackComponent),
      },
      {
        path: 'profiles',
        loadChildren: () =>
          import('./pages/profiles/profile.routes').then((m) => m.PROFILES_ROUTES),
      },
      {
        path: 'learning-paths',
        loadChildren: () =>
          import('./pages/learning-path/learning-path.routes').then((m) => m.LEARNING_PATH_ROUTES),
      },
      {
        path: 'history',
        canActivate: [authGuard],
        title: 'History',
        loadComponent: () => import('./pages/history/history').then((m) => m.HistoryPage),
      },
      {
        path: 'monitoring',
        canActivate: [authGuard],
        title: 'Monitoring',
        loadComponent: () => import('./pages/monitoring/monitoring').then((m) => m.MonitoringPage),
      },
      {
        path: 'courses',
        loadChildren: () => import('./pages/courses/course.routes').then((m) => m.COURSES_ROUTES),
      },
    ],
  },
  {
    path: '**',
    component: MainLayout,
    loadChildren: () => import('./pages/not-found/not-found.routes').then((m) => m.NOTFOUND_ROUTES),
  },
];
