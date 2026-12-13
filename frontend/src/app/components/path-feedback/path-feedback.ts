import { ChangeDetectionStrategy, Component, inject, input, linkedSignal, signal } from '@angular/core';
import { EduflexLearningPath, PathFeedbackRecord } from '../../models';
import { ApiService } from '../../services/api.service';
import { StorageService } from '../../services/storage.service';
import { apiErrorMessage } from '../../utils/utils';

/**
 * Thumbs up or down on a generated path, with an optional reason (D39).
 * Anyone may give it. The first choice creates the feedback (POST
 * /feedback); later changes use its id (PUT /feedback/<id>). This browser
 * remembers the id and choice per path, keyed by the path's trace id (or
 * the saved path's id for paths made before trace ids were kept).
 */
@Component({
  selector: 'app-path-feedback',
  templateUrl: './path-feedback.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PathFeedbackComponent {
  private readonly api = inject(ApiService);
  private readonly storage = inject(StorageService);

  readonly path = input<EduflexLearningPath | null>(null);
  /** The saved route's id; the storage key when the path has no trace id. */
  readonly pathKey = input<string | null | undefined>(null);

  /** What this browser sent for the current path; resets when the path changes. */
  readonly record = linkedSignal<PathFeedbackRecord | null>(() => {
    const key = this.storageKey();
    return key ? this.storage.getItem<PathFeedbackRecord>(key) : null;
  });
  readonly reason = linkedSignal(() => this.record()?.reason ?? '');
  readonly saving = signal(false);
  readonly message = signal<string | null>(null);
  readonly reasonSent = linkedSignal(() => !!this.record()?.reason);

  readonly maxReason = 1000;

  private storageKey(): string | null {
    const key = this.path()?.trace_id ?? this.pathKey();
    return key ? `path_feedback:${key}` : null;
  }

  rate(rating: 1 | -1): void {
    if (this.saving() || this.record()?.rating === rating) return;
    this.save(rating, this.record()?.reason ?? null);
  }

  sendReason(): void {
    const record = this.record();
    if (!record || this.saving()) return;
    this.save(record.rating, this.reason().trim() || null);
  }

  private save(rating: 1 | -1, reason: string | null): void {
    const path = this.path();
    const record = this.record();
    if (!path) return;
    this.saving.set(true);
    this.message.set(null);
    const request = record
      ? this.api.updateFeedback(record.id, rating, reason)
      : this.api.sendFeedback({
          rating,
          reason,
          trace_id: path.trace_id ?? null,
          course_titles: path.courses.map((course) => course.label),
          target_title: path.label,
          learner_text: path.learner_text ?? null,
        });
    request.subscribe({
      next: ({ id }) => {
        const saved: PathFeedbackRecord = { id, rating, reason };
        const key = this.storageKey();
        if (key) this.storage.setItem(key, saved);
        this.record.set(saved);
        this.saving.set(false);
        this.message.set(reason ? 'Thanks for your feedback.' : null);
      },
      error: (err) => {
        this.saving.set(false);
        this.message.set(apiErrorMessage(err, 'Sending your feedback failed. Please try again.'));
      },
    });
  }
}
