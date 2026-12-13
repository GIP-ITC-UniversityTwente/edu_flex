import { Routes } from '@angular/router';
import { CourseDetailPage } from './course-detail/course-detail';
import { CoursesPage } from './courses';
export const COURSES_ROUTES: Routes = [
  {
    path: '',
    component: CoursesPage,
    title: 'List of Courses',
  },
  {
    path: ':id',
    component: CourseDetailPage,
    title: 'Course Detail',
  },
];
