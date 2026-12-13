import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { EduflexLearningPath } from '../../models';

/**
 * What a path leaves open: target skills no course teaches, and the
 * background each course assumes (D33). Renders nothing when both are empty.
 */
@Component({
  selector: 'app-path-notes',
  templateUrl: './path-notes.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PathNotesComponent {
  readonly path = input<EduflexLearningPath | null>(null);

  /** Paths made before skills_missing was kept have none. */
  readonly missingSkills = computed(() => this.path()?.skills_missing ?? []);

  readonly assumedBackground = computed(() =>
    (this.path()?.courses ?? [])
      .filter((course) => (course.assumed_background ?? []).length > 0)
      .map((course) => ({ label: course.label, items: course.assumed_background! })),
  );
}
