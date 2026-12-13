import { Routes } from '@angular/router';
import { NotFoundPage } from './not-found';

export const NOTFOUND_ROUTES: Routes = [
  {
    path: '',
    component: NotFoundPage,
    title: 'Page Not Found',
  },
];
