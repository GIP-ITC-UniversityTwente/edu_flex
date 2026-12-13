import { Component, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';

import { LearningPathComponent } from 'spacesuite-learning-path-vis-lib';
import { ActivatedRoute } from '@angular/router';
import { StorageService } from '../../../services/storage.service';
import { ApiService } from '../../../services/api.service';
import { AuthService } from '../../../services/auth.service';
import { CareerRoute, EduflexLearningPath } from '../../../models';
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

  ngOnInit(): void {
    const routeId = this.route.snapshot?.paramMap.get('id');

    if (routeId) {
      this.loadPath(routeId);
    }
  }

  loadPath(routeId: string) {
    this.apiService.getPath(routeId).subscribe({
      next: (path) => {
        this.selectedLearningPath.set(withExtractedSkills(path));
      },
      error: (response) => {
        console.log('Failed to load paths: ' + (response.error?.msg ?? ''));
        const route = this.storageService.getRouteById(routeId);
        this.selectedLearningPath.set(withExtractedSkills(route));
      },
    });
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
