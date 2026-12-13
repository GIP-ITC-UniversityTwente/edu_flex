import { Component, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';

import { LearningPathComponent } from 'spacesuite-learning-path-vis-lib';
import { ActivatedRoute } from '@angular/router';
import { StorageService } from '../../../services/storage.service';
import { ApiService } from '../../../services/api.service';
import { AuthService } from '../../../services/auth.service';
import { EduflexLearningPath } from '../../../models';
import { PathNotesComponent } from '../../../components/path-notes/path-notes';

@Component({
  selector: 'app-learning-path-detail-page',
  imports: [CommonModule, LearningPathComponent, PathNotesComponent],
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
        this.selectedLearningPath.set(path?.learningPath || null);
      },
      error: (response) => {
        console.log('Failed to load paths: ' + (response.error?.msg ?? ''));
        const route = this.storageService.getRouteById(routeId);
        this.selectedLearningPath.set(route?.learningPath || null);
      },
    });
  }
}
