import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';
import { EduflexLearningPath } from '../../models';

export type TargetState = 'have' | 'covered' | 'missing';

export interface TargetSkill {
  label: string;
  state: TargetState;
}

/**
 * The backend compares target skills without their parenthetical examples
 * (`clean_for_embedding` in trajectory_builder.py), so covered and missing
 * skills come back in that form. Match on the same form.
 */
export const skillKey = (skill: string): string => skill.replace(/\s*\(.*?\)/g, '').trim().toLowerCase();

/**
 * What a path does with the learner's goal: how many target skills it covers,
 * the skills the model read from the learner's text, and which target skills
 * each course adds. Sections without data are left out (older saved paths
 * have no extracted skills).
 */
@Component({
  selector: 'app-path-summary',
  templateUrl: './path-summary.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PathSummaryComponent {
  readonly path = input<EduflexLearningPath | null>(null);

  /** Target skills courses on the path teach (the path's concepts are the backend's skills_covered). */
  private readonly covered = computed(() => (this.path()?.concepts ?? []).map((c) => c.label));

  private readonly missing = computed(() => this.path()?.skills_missing ?? []);

  readonly currentSkills = computed(() => this.path()?.current_skills ?? []);

  /** True when the path carries the model's reading of the learner's text. */
  readonly hasExtracted = computed(() => this.path()?.target_skills !== undefined);

  /**
   * Every target skill with what the path does with it. Without the extracted
   * target skills (older paths), the targets are the covered plus the missing ones.
   */
  readonly targets = computed<TargetSkill[]>(() => {
    const covered = new Set(this.covered().map(skillKey));
    const missing = new Set(this.missing().map(skillKey));
    const labels = this.path()?.target_skills ?? [...this.covered(), ...this.missing()];
    const seen = new Set<string>();
    const targets: TargetSkill[] = [];
    for (const label of labels) {
      const key = skillKey(label);
      if (!key || seen.has(key)) continue;
      seen.add(key);
      const state: TargetState = missing.has(key) ? 'missing' : covered.has(key) ? 'covered' : 'have';
      targets.push({ label, state });
    }
    return targets;
  });

  readonly counts = computed(() => {
    const counts = { have: 0, covered: 0, missing: 0 };
    for (const t of this.targets()) counts[t.state]++;
    return counts;
  });

  /** Share of target skills that are met after the path (already had, or taught). */
  readonly percentMet = computed(() => {
    const total = this.targets().length;
    const { have, covered } = this.counts();
    return total ? Math.round(((have + covered) / total) * 100) : 0;
  });

  /** Per course, the target skills it adds. Empty for a course taken to meet a later course's prerequisites. */
  readonly courseReasons = computed(() => {
    const labels = new Map((this.path()?.concepts ?? []).map((c) => [c.id, c.label]));
    return (this.path()?.courses ?? []).map((course) => ({
      label: course.label,
      skills: (course.conceptIds ?? []).map((id) => labels.get(id)).filter((l): l is string => !!l),
    }));
  });
}
