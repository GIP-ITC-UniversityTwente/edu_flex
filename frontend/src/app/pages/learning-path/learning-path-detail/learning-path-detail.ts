import { Component, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';

import { LearningPathComponent } from 'spacesuite-learning-path-vis-lib';
import { ActivatedRoute, Router } from '@angular/router';
import { StorageService } from '../../../services/storage.service';
import { ApiService } from '../../../services/api.service';
import { AuthService } from '../../../services/auth.service';
import { CareerRoute, EduflexLearningPath, PathCorrections } from '../../../models';
import { apiErrorMessage, emptyPathMessage, routeFromResponse } from '../../../utils/utils';
import { PathNotesComponent } from '../../../components/path-notes/path-notes';
import { PathSummaryComponent } from '../../../components/path-summary/path-summary';

@Component({
  selector: 'app-learning-path-detail-page',
  imports: [CommonModule, LearningPathComponent, PathNotesComponent, PathSummaryComponent],
  templateUrl: './learning-path-detail.html',
  styleUrl: './learning-path-detail.scss',
})
export class LearningPathDetailPage implements OnInit {
  readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  readonly storageService = inject(StorageService);

  readonly apiService = inject(ApiService);
  readonly authService = inject(AuthService);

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

  readonly rebuilding = signal(false);
  readonly rebuildMessage = signal<string | null>(null);

  ngOnInit(): void {
    // A rebuilt path opens at a new id on this same page, so follow the id
    this.route.paramMap.subscribe((params) => {
      const routeId = params.get('id');
      if (routeId) this.loadPath(routeId);
    });
  }

  loadPath(routeId: string) {
    this.rebuildMessage.set(null);
    this.apiService.getPath(routeId).subscribe({
      next: (path) => this.show(path),
      error: (response) => {
        console.log('Failed to load paths: ' + (response.error?.msg ?? ''));
        this.show(this.storageService.getRouteById(routeId));
      },
    });
  }

  private show(route: CareerRoute | null | undefined): void {
    this.selectedRoute.set(route ?? null);
    this.selectedLearningPath.set(withExtractedSkills(route));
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
        const next = routeFromResponse(response, old?.sourceTitle ?? '', old?.targetTitle ?? path.label);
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
export function withExtractedSkills(route: CareerRoute | null | undefined): EduflexLearningPath | null {
  const path = route?.learningPath;
  if (!path) return null;
  return {
    ...path,
    current_skills: path.current_skills ?? route.current_skills,
    target_skills: path.target_skills ?? route.target_skills,
  };
}
