import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';
import { EduflexLearningPath } from '../../models';

/**
 * Progress on a saved path (D38): the learner ticks the courses they have
 * finished. The parent shows it only to whoever may track the path (its
 * owner, or the browser that holds a path made while logged out) and stores
 * the ticks; this component only emits the new list, in path order.
 */
@Component({
  selector: 'app-path-progress',
  templateUrl: './path-progress.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PathProgressComponent {
  readonly path = input<EduflexLearningPath | null>(null);
  /** Titles of the finished courses. */
  readonly completed = input<string[]>([]);
  readonly saving = input(false);
  readonly message = input<string | null>(null);
  readonly changed = output<string[]>();

  readonly courses = computed(() => (this.path()?.courses ?? []).map((course) => course.label));
  private readonly done = computed(() => new Set(this.completed()));
  readonly doneCount = computed(() => this.courses().filter((title) => this.done().has(title)).length);
  readonly percent = computed(() =>
    this.courses().length ? Math.round((this.doneCount() / this.courses().length) * 100) : 0,
  );

  isDone(title: string): boolean {
    return this.done().has(title);
  }

  toggle(title: string): void {
    if (this.saving()) return;
    const done = new Set(this.completed());
    if (done.has(title)) done.delete(title);
    else done.add(title);
    this.changed.emit(this.courses().filter((t) => done.has(t)));
  }
}
