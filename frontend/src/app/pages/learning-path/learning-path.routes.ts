import { Routes } from '@angular/router';
import { LearningPathDetailPage } from './learning-path-detail/learning-path-detail';
import { LearningPathListPage } from './learning-path-list/learning-path-list';

export const LEARNING_PATH_ROUTES: Routes = [
  {
    path: '',
    component: LearningPathListPage,
    title: 'My Learning Paths',
  },
  {
    path: ':id',
    component: LearningPathDetailPage,
    title: 'Learning Path Detail',
  },
];
