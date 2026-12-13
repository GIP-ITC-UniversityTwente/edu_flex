import { ChangeDetectionStrategy, Component, computed, input, linkedSignal, output } from '@angular/core';
import { EduflexLearningPath, PathCorrections } from '../../models';
import { parseCredits } from '../../utils/utils';

export type TargetState = 'have' | 'covered' | 'missing';

/** A course the learner has already done, or wants left out. */
export type CourseMark = 'done' | 'remove';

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

  // ── Correct and regenerate (D37) ─────────────────────────────────────────
  /** The page can rebuild a corrected path (path detail, history). */
  readonly editable = input(false);
  /** A rebuild is running. */
  readonly rebuilding = input(false);
  /** Why the last rebuild gave no new path, or what failed; null otherwise. */
  readonly rebuildMessage = input<string | null>(null);
  readonly rebuild = output<PathCorrections>();

  /** Corrections need the learner's text and goal; paths saved before D37 have neither. */
  readonly canCorrect = computed(
    () => this.editable() && !!this.path()?.learner_text && !!this.path()?.target_skills?.length,
  );

  /** Target skills the learner says they already know; cleared when the path changes. */
  readonly known = linkedSignal<EduflexLearningPath | null, ReadonlySet<string>>({
    source: this.path,
    computation: () => new Set<string>(),
  });

  /** Courses marked done or to remove, by title; cleared when the path changes. */
  readonly courseMarks = linkedSignal<EduflexLearningPath | null, ReadonlyMap<string, CourseMark>>({
    source: this.path,
    computation: () => new Map<string, CourseMark>(),
  });

  readonly correctionCount = computed(() => this.known().size + this.courseMarks().size);

  toggleKnown(skill: string): void {
    const next = new Set(this.known());
    if (!next.delete(skill)) next.add(skill);
    this.known.set(next);
  }

  /** Marks a course done or to remove; the same mark again unmarks it. */
  markCourse(title: string, mark: CourseMark): void {
    const next = new Map(this.courseMarks());
    if (next.get(title) === mark) next.delete(title);
    else next.set(title, mark);
    this.courseMarks.set(next);
  }

  clearCorrections(): void {
    this.known.set(new Set());
    this.courseMarks.set(new Map());
  }

  requestRebuild(): void {
    if (!this.correctionCount() || this.rebuilding()) return;
    const marked = (mark: CourseMark) =>
      [...this.courseMarks()].filter(([, m]) => m === mark).map(([title]) => title);
    this.rebuild.emit({
      known_skills: [...this.known()],
      excluded_courses: marked('remove'),
      completed_courses: marked('done'),
    });
  }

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

  /**
   * Per course, the target skills it adds (empty for a course taken to meet a
   * later course's prerequisites) and its credits: a number, null when the
   * catalogue lists none, undefined on paths saved before credits were kept.
   */
  readonly courseReasons = computed(() => {
    const labels = new Map((this.path()?.concepts ?? []).map((c) => [c.id, c.label]));
    return (this.path()?.courses ?? []).map((course) => ({
      label: course.label,
      skills: (course.conceptIds ?? []).map((id) => labels.get(id)).filter((l): l is string => !!l),
      credits: course.credits === undefined ? undefined : parseCredits(course.credits),
    }));
  });

  /** Total credits of the path, or null on paths saved before credits were kept. */
  readonly totals = computed(() => {
    const courses = this.courseReasons();
    if (!courses.length || courses.every((c) => c.credits === undefined)) return null;
    const listed = courses.filter((c) => typeof c.credits === 'number');
    return {
      credits: formatCredits(listed.reduce((sum, c) => sum + (c.credits as number), 0)),
      unlisted: courses.length - listed.length,
    };
  });

  readonly formatCredits = formatCredits;
}

/** 2.5 -> "2.5", 20 -> "20". */
export const formatCredits = (credits: number): string =>
  credits.toLocaleString('en', { maximumFractionDigits: 1 });
