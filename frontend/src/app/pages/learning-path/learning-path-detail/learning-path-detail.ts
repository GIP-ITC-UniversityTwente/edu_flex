import { Component, computed, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';

import { LearningPathComponent, ThemeService } from 'spacesuite-learning-path-vis-lib';
import { ActivatedRoute, Router } from '@angular/router';
import { StorageService } from '../../../services/storage.service';
import { ApiService } from '../../../services/api.service';
import { AuthService } from '../../../services/auth.service';
import { CareerRoute, EduflexLearningPath, PathCorrections } from '../../../models';
import {
  apiErrorMessage,
  emptyPathMessage,
  routeFromResponse,
  withProgress,
} from '../../../utils/utils';
import { PathNotesComponent } from '../../../components/path-notes/path-notes';
import { PathSummaryComponent } from '../../../components/path-summary/path-summary';
import { PathProgressComponent } from '../../../components/path-progress/path-progress';
import { PathFeedbackComponent } from '../../../components/path-feedback/path-feedback';

@Component({
  selector: 'app-learning-path-detail-page',
  imports: [
    CommonModule,
    RouterLink,
    LearningPathComponent,
    PathNotesComponent,
    PathSummaryComponent,
    PathProgressComponent,
    PathFeedbackComponent,
  ],
  templateUrl: './learning-path-detail.html',
  styleUrl: './learning-path-detail.scss',
})
export class LearningPathDetailPage implements OnInit {
  readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  readonly storageService = inject(StorageService);

  readonly apiService = inject(ApiService);
  readonly authService = inject(AuthService);
  readonly themeService = inject(ThemeService);

  currentUser$ = this.authService.currentUser$;

  isResizing = signal(false);
  minWidth = 200;
  maxWidth = 700;

  learningPathExpanded = true;
  coursesExpanded = false;
  profileExpanded = false;

  selectedLearningPath = signal<EduflexLearningPath | null>(null);
  /** The saved route around the path: its titles name a rebuilt path too. */
  private readonly selectedRoute = signal<CareerRoute | null>(null);
  /** The shown route's id (feedback keys paths without a trace id by it). */
  readonly routeId = computed(() => this.selectedRoute()?.id ?? null);

  readonly rebuilding = signal(false);
  readonly rebuildMessage = signal<string | null>(null);

  /**
   * Progress (D38): the owner of a saved path (the backend sends
   * `completed_courses` only to them) or the browser holding a path made
   * while logged out may tick finished courses.
   */
  readonly canTrack = signal(false);
  private readonly inLocalStorage = signal(false);
  readonly completed = signal<string[]>([]);
  readonly progressSaving = signal(false);
  readonly progressMessage = signal<string | null>(null);

  /** What the library draws: with the ticks when the path is tracked. */
  readonly drawnPath = computed(() => {
    const path = this.selectedLearningPath();
    return path && this.canTrack() ? withProgress(path, this.completed()) : path;
  });

  ngOnInit(): void {
    // A rebuilt path opens at a new id on this same page, so follow the id
    this.route.paramMap.subscribe((params) => {
      const routeId = params.get('id');
      if (routeId) this.loadPath(routeId);
    });
    this.themeService.setColorMode('light');
  }

  loadPath(routeId: string) {
    this.rebuildMessage.set(null);
    this.apiService.getPath(routeId).subscribe({
      next: (path) => this.show(path, false),
      error: (response) => {
        console.log('Failed to load paths: ' + (response.error?.msg ?? ''));
        this.show(this.storageService.getRouteById(routeId), true);
      },
    });
  }

  private show(route: CareerRoute | null | undefined, fromLocalStorage: boolean): void {
    this.selectedRoute.set(route ?? null);
    this.selectedLearningPath.set(withExtractedSkills(route));
    this.inLocalStorage.set(fromLocalStorage && !!route);
    this.canTrack.set(!!route && (fromLocalStorage || Array.isArray(route.completed_courses)));
    this.completed.set(route?.completed_courses ?? []);
    this.progressMessage.set(null);
  }

  /**
   * Store new ticks (D38): in local storage for a path made while logged out,
   * otherwise through PUT /paths/<id>/progress. The ticks show at once and
   * go back if saving fails.
   */
  onProgress(completed: string[]): void {
    const route = this.selectedRoute();
    if (!route || !this.canTrack() || this.progressSaving()) return;
    const before = this.completed();
    this.completed.set(completed);
    this.progressMessage.set(null);
    if (this.inLocalStorage()) {
      const updated = { ...route, completed_courses: completed };
      this.selectedRoute.set(updated);
      this.storageService.updateRoute(updated);
      return;
    }
    this.progressSaving.set(true);
    this.apiService.setPathProgress(route.id, completed).subscribe({
      next: (saved) => {
        this.progressSaving.set(false);
        this.completed.set(saved.completed_courses);
      },
      error: (err) => {
        this.progressSaving.set(false);
        this.completed.set(before);
        this.progressMessage.set(
          apiErrorMessage(err, 'Saving your progress failed. Please try again.'),
        );
      },
    });
  }

  /**
   * Rebuilds the path with the learner's corrections (D37) and opens the new
   * one, saved like the home page saves paths: through POST /paths when
   * logged in, in local storage otherwise. The old path stays.
   */
  onRebuild(corrections: PathCorrections): void {
    const path = this.selectedLearningPath();
    if (!path || this.rebuilding()) return;
    this.rebuilding.set(true);
    this.rebuildMessage.set(null);
    this.apiService.refinePath(path, corrections).subscribe({
      next: (response) => {
        const notice = emptyPathMessage(response);
        if (notice) {
          this.rebuilding.set(false);
          this.rebuildMessage.set(`${notice} Your path was not changed.`);
          return;
        }
        const old = this.selectedRoute();
        const next = routeFromResponse(
          response,
          old?.sourceTitle ?? '',
          old?.targetTitle ?? path.label,
        );
        this.keepAndOpen(next);
      },
      error: (err) => this.rebuildFailed(err, 'Rebuilding the path failed. Please try again.'),
    });
  }

  private keepAndOpen(route: CareerRoute): void {
    if (!this.authService.isLoggedInSnapshot()) {
      this.storageService.setRoutesData([route]);
      this.open(route.id);
      return;
    }
    this.apiService.addPath(route).subscribe({
      next: (saved) => this.open(saved.id),
      error: (err) => this.rebuildFailed(err, 'The path was rebuilt but could not be saved.'),
    });
  }

  private open(id: string): void {
    this.rebuilding.set(false);
    this.router.navigate(['/learning-paths', id]);
  }

  private rebuildFailed(err: unknown, fallback: string): void {
    this.rebuilding.set(false);
    this.rebuildMessage.set(apiErrorMessage(err, fallback));
  }
}

/**
 * The route's learning path with the extracted skills filled in. Paths saved
 * before the learning path carried them still have them on the route itself.
 */
export function withExtractedSkills(
  route: CareerRoute | null | undefined,
): EduflexLearningPath | null {
  const path = route?.learningPath;
  if (!path) return null;
  return {
    ...path,
    current_skills: path.current_skills ?? route.current_skills,
    target_skills: path.target_skills ?? route.target_skills,
  };
}
