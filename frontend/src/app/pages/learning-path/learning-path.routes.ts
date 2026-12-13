import { Routes } from '@angular/router';
import { LearningPathDetailPage } from './learning-path-detail/learning-path-detail';
import { LearningPathListPage } from './learning-path-list/learning-path-list';
import { LearningPathComparePage } from './learning-path-compare/learning-path-compare';

export const LEARNING_PATH_ROUTES: Routes = [
  {
    path: '',
    component: LearningPathListPage,
    title: 'My Learning Paths',
  },
  {
    // Before ':id', so 'compare' is not read as a path id (D41)
    path: 'compare',
    component: LearningPathComparePage,
    title: 'Compare Learning Paths',
  },
  {
    path: ':id',
    component: LearningPathDetailPage,
    title: 'Learning Path Detail',
  },
];
