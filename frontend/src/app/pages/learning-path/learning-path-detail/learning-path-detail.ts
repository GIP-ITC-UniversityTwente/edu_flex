import { Component, inject, signal, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Subscription } from 'rxjs';

import { LearningPathComponent, LearningPath } from 'spacesuite-learning-path-vis-lib';
import { ActivatedRoute } from '@angular/router';
import { StorageService } from '../../../services/storage.service';
import { ApiService } from '../../../services/api.service';
import { AuthService } from '../../../services/auth.service';
import { User } from '../../../models';

@Component({
  selector: 'app-learning-path-detail-page',
  imports: [CommonModule, LearningPathComponent],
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

  selectedLearningPath = signal<LearningPath | null>(null);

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
