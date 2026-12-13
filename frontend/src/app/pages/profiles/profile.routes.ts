import { Routes } from '@angular/router';
import { ProfileDetailPage } from './profile-detail/profile-detail';
import { ProfilesPage } from './profiles';

export const PROFILES_ROUTES: Routes = [
  {
    path: '',
    component: ProfilesPage,
    title: 'List of Occupational Profiles',
  },
  {
    path: ':id',
    component: ProfileDetailPage,
    title: 'Occupational Profile Detail',
  },
];
