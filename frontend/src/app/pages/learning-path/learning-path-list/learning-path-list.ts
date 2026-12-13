import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CareerRoute, Difficulty, User } from '../../../models';
import { StorageService } from '../../../services/storage.service';
import { RouterModule } from '@angular/router';
import { ApiService } from '../../../services/api.service';
import { AuthService } from '../../../services/auth.service';
import { ConfirmDialogService } from '../../../components/confirm-dialog/confirm-dialog.service';
import { ToastService } from '../../../components/toast/toast.service';

@Component({
  selector: 'app-learning-path-list',
  imports: [CommonModule, RouterModule],
  templateUrl: './learning-path-list.html',
  styleUrl: './learning-path-list.scss',
})
export class LearningPathListPage implements OnInit {
  readonly storageService = inject(StorageService);
  readonly apiService = inject(ApiService);
  readonly authService = inject(AuthService);
  readonly confirmDialog = inject(ConfirmDialogService);
  readonly toast = inject(ToastService);
  currentUser$ = this.authService.currentUser$;

  featuredRoutes = signal<CareerRoute[]>([]);

  /** Ids of the paths picked for comparison, at most two (D41). */
  readonly compareIds = signal<string[]>([]);
  readonly compareQuery = computed(() => {
    const [a, b] = this.compareIds();
    return { a, b };
  });

  isPicked(id: string): boolean {
    return this.compareIds().includes(id);
  }

  toggleCompare(id: string): void {
    const ids = this.compareIds();
    if (ids.includes(id)) this.compareIds.set(ids.filter((i) => i !== id));
    else if (ids.length < 2) this.compareIds.set([...ids, id]);
  }

  readonly difficultyLabel: Record<Difficulty, string> = {
    steady: 'Steady trail',
    moderate: 'Moderate climb',
    strenuous: 'Strenuous ascent',
  };

  readonly difficultyClass: Record<Difficulty, string> = {
    steady: 'bg-[#EFEAF6] text-[#6A5A9E]',
    moderate: 'bg-[#EAF1EC] text-[#2F6E66]',
    strenuous: 'bg-[#F7E9E3] text-[#C9603F]',
  };

  sparklinePath(points: number[]): string {
    const width = 260;
    const height = 46;
    const step = width / (points.length - 1);
    return points
      .map(
        (value, i) =>
          `${i === 0 ? 'M' : 'L'}${Math.round(i * step)},${Math.round(height - value * height)}`,
      )
      .join(' ');
  }

  ngOnInit(): void {
    this.loadPaths();
  }

  protected delete(route: CareerRoute): void {
    this.confirmDialog
      .confirm({
        title: 'Delete Path',
        message: `Delete this path, '${route.sourceTitle} → ${route.targetTitle}'?`,
        variant: 'warning',
        confirmLabel: 'Yes',
        cancelLabel: 'No',
      })
      .then((confirmed) => {
        if (confirmed) {
          this.apiService.deletePath(route.id!).subscribe({
            next: () => {
              this.toast.success('Learning path deleted.');
              this.loadPaths();
            },
            error: () => {
              this.toast.error('Failed to delete path');
            },
          });
        }
      });
  }

  publish(route: CareerRoute) {
    this.apiService.publishPath(route.id!, route.is_public ? false : true).subscribe({
      next: () => {
        this.toast.success('Learning path visibility changed.');
        this.loadPaths();
      },
      error: () => {
        this.toast.error('Failed to publish path');
      },
    });
  }

  loadPaths() {
    this.apiService.getPaths().subscribe({
      next: (paths) => {
        if (paths.length > 0) {
          this.featuredRoutes.set(paths);
        } else {
          this.featuredRoutes.set(this.storageService.getRoutesData() ?? []);
        }
      },
      error: (response) => {
        console.log('Failed to load paths: ' + (response.error?.msg ?? ''));
        this.featuredRoutes.set(this.storageService.getRoutesData() ?? []);
      },
    });
  }
}
