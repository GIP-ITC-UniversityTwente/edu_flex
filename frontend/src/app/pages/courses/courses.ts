import {
  ChangeDetectionStrategy,
  Component,
  computed,
  inject,
  OnInit,
  signal,
} from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import * as uuid from 'uuid';

import { ApiService } from '../../services/api.service';
import { CourseDifficulty } from 'spacesuite-learning-path-vis-lib';
import { Course, CourseRequest, CourseResponse } from '../../models';

import { CourseFormDrawerComponent } from './course-form-drawer.component';
import { AuthService } from '../../services/auth.service';
import { ToastService } from '../../components/toast/toast.service';
import { ConfirmDialogService } from '../../components/confirm-dialog/confirm-dialog.service';
import { apiErrorMessage } from '../../utils/utils';

type DifficultyFilter = 'all' | CourseDifficulty;

@Component({
  selector: 'app-courses',
  imports: [CommonModule, RouterModule, FormsModule, CourseFormDrawerComponent],
  templateUrl: './courses.html',
  styleUrl: './courses.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CoursesPage implements OnInit {
  readonly apiService = inject(ApiService);
  readonly toast = inject(ToastService);
  private authService = inject(AuthService);
  private confirmDialog = inject(ConfirmDialogService);
  currentUser$ = this.authService.currentUser$;

  courses = signal<Course[]>([]);

  protected readonly difficultyOptions: DifficultyFilter[] = [
    'all',
    'beginner',
    'intermediate',
    'advanced',
    'unknown',
  ];

  protected readonly searchTerm = signal('');
  protected readonly difficultyFilter = signal<DifficultyFilter>('all');
  protected readonly pageSize = signal(6);
  protected readonly currentPage = signal(1);
  protected readonly isDrawerOpen = signal(false);
  protected readonly editingCourse = signal<Course | null>(null);

  ngOnInit(): void {
    this.loadCourses();
  }

  protected readonly filteredCourses = computed(() => {
    const term = this.searchTerm().trim().toLowerCase();
    const difficulty = this.difficultyFilter();

    return this.courses().filter((course) => {
      if (difficulty !== 'all' && course.difficulty !== difficulty) {
        return false;
      }
      if (!term) {
        return true;
      }

      const haystack = [
        course.label,
        course.description ?? '',
        course.organization ?? '',
        ...(course.skills ?? []),
        ...(course.prerequisite_skills ?? []),
      ]
        .join(' ')
        .toLowerCase();

      return haystack.includes(term);
    });
  });

  protected readonly totalPages = computed(() =>
    Math.max(1, Math.ceil(this.filteredCourses().length / this.pageSize())),
  );

  protected readonly pagedCourses = computed(() => {
    const page = this.currentPage();
    const size = this.pageSize();
    const start = (page - 1) * size;
    return this.filteredCourses().slice(start, start + size);
  });

  protected readonly pageNumbers = computed(() => {
    const total = this.totalPages();
    const current = this.currentPage();
    const windowSize = Math.min(5, total);

    let start = Math.max(1, current - Math.floor(windowSize / 2));
    const end = Math.min(total, start + windowSize - 1);
    start = Math.max(1, end - windowSize + 1);

    return Array.from({ length: end - start + 1 }, (_, i) => start + i);
  });

  protected readonly resultCountLabel = computed(() => {
    const count = this.filteredCourses().length;
    return count === 1 ? '1 course' : `${count} courses`;
  });

  protected onSearchChange(value: string): void {
    this.searchTerm.set(value);
    this.currentPage.set(1);
  }

  protected onDifficultyChange(value: DifficultyFilter): void {
    this.difficultyFilter.set(value);
    this.currentPage.set(1);
  }

  protected goToPage(page: number): void {
    this.currentPage.set(Math.min(Math.max(page, 1), this.totalPages()));
  }

  protected nextPage(): void {
    this.goToPage(this.currentPage() + 1);
  }

  protected previousPage(): void {
    this.goToPage(this.currentPage() - 1);
  }

  protected openAddDrawer(): void {
    this.editingCourse.set(null);
    this.isDrawerOpen.set(true);
  }

  protected openEditDrawer(course: Course): void {
    this.editingCourse.set(course);
    this.isDrawerOpen.set(true);
  }

  protected closeDrawer(): void {
    this.isDrawerOpen.set(false);
    this.editingCourse.set(null);
  }

  protected onCourseSaved(course: Course): void {
    const newCourse: CourseRequest = {
      content: course.description!,
      title: course.label,
      credits: course.duration!,
      skills_gained: course.skills ?? [],
      prerequisite_skills: course.prerequisite_skills ?? [],
      url: course.uri!,
      is_public: course.is_public ?? false,
      organization: course.organization ?? '',
      difficulty: course.difficulty ?? 'unknown',
    };
    if (this.editingCourse()) {
      this.apiService.updateCourse(course.id!, newCourse).subscribe({
        next: (addedCourse) => {
          this.loadCourses();
          this.toast.success('Course updated successfully.');
          console.log('Editec course: ', addedCourse);
        },
        error: (error) => {
          this.toast.error(apiErrorMessage(error, 'There was an error when updating the course.'));
          console.log(error);
        },
      });
    } else {
      this.apiService.addCourse(newCourse).subscribe({
        next: (addedCourse) => {
          this.loadCourses();
          this.difficultyFilter.set('all');
          this.searchTerm.set('');
          this.currentPage.set(1);
          this.toast.success('Course added successfully.');
        },
        error: (error) => {
          this.toast.error(apiErrorMessage(error, 'There was an error when adding the new course.'));
          console.log(error);
        },
      });
    }
    this.isDrawerOpen.set(false);
    this.editingCourse.set(null);
  }

  /** Small "course code" badge, e.g. "POS-104", derived from the title. */
  protected courseCode(course: Course, index: number): string {
    const letters = (course.label.match(/[A-Za-z]/g) ?? ['C']).slice(0, 3).join('').toUpperCase();
    const num = 100 + index * 4;
    return `${letters}-${num}`;
  }

  protected difficultyClasses(difficulty: CourseDifficulty): string {
    switch (difficulty) {
      case 'beginner':
        return 'bg-emerald-50 text-emerald-700 ring-emerald-600/20';
      case 'intermediate':
        return 'bg-amber-50 text-amber-700 ring-amber-600/20';
      case 'advanced':
        return 'bg-rose-50 text-rose-700 ring-rose-600/20';
      default:
        return 'bg-slate-100 text-slate-600 ring-slate-500/20';
    }
  }

  protected filterPillClasses(option: DifficultyFilter): string {
    return this.difficultyFilter() === option
      ? 'bg-[#1E3A5F] text-white'
      : 'bg-slate-100 text-slate-600 hover:bg-slate-200';
  }

  protected trackByCourseId(index: number, course: Course): string {
    return course.id ?? `${course.label}-${index}`;
  }

  protected delete(course: Course): void {
    this.confirmDialog
      .confirm({
        title: 'Delete course',
        message: `Delete this course, '${course.label}'?`,
        variant: 'warning',
        confirmLabel: 'Yes',
        cancelLabel: 'No',
      })
      .then((confirmed) => {
        if (confirmed) {
          this.apiService.deleteCourse(course.id!).subscribe({
            next: () => {
              this.toast.success('Course deleted.');
              this.loadCourses();
            },
            error: (error) => {
              this.toast.error(apiErrorMessage(error, 'Failed to delete course.'));
            },
          });
        }
      });
  }

  loadCourses(): void {
    // Fetch courses from the apiService and initialize the courses
    this.apiService.getCourses().subscribe({
      next: (fetchedCourses) => {
        this.courses.set(
          fetchedCourses.map((course: any) => {
            let duration = null;
            const credits = course.credits;
            if (credits) {
              const stringMatches = credits.match(/\d+/g) || [];
              const numbers = stringMatches.map(Number);
              if (numbers.length > 0) {
                duration = `${numbers.slice(0, 2).join('.') * 28} hours`;
              }
            }
            return {
              id: course.id ?? uuid.v4(),
              label: course.title,
              uri: course.url,
              description: course.content,
              difficulty: course.difficulty ?? 'unknown',
              duration: duration,
              skills: course.skills_gained ?? [],
              prerequisite_skills: course.prerequisite_skills ?? [],
              author_id: course.author_id,
              learning_objectives: course.learning_outcomes,
              organization: course.organization,
              is_public: course.is_public,
            };
          }) as Course[],
        );
      },
      error: (response) => {
        this.toast.error(apiErrorMessage(response, 'Failed to load courses.'));
        this.courses.set([]);
      },
    });
  }
}
