import { EduflexLearningPath } from '../models';
import { parseCredits } from './utils';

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
 * Every target skill with what the path does with it: already had, taught by
 * the path, or not covered. Without the extracted target skills (older
 * paths), the targets are the covered plus the missing ones.
 */
export function targetSkills(path: EduflexLearningPath | null | undefined): TargetSkill[] {
  const coveredLabels = (path?.concepts ?? []).map((c) => c.label);
  const missingLabels = path?.skills_missing ?? [];
  const covered = new Set(coveredLabels.map(skillKey));
  const missing = new Set(missingLabels.map(skillKey));
  const labels = path?.target_skills ?? [...coveredLabels, ...missingLabels];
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
}

/** The figures two paths are compared on (D41). */
export interface PathStats {
  courses: string[];
  targets: TargetSkill[];
  /** Target skills met after the path: already had plus taught. */
  met: number;
  percentMet: number;
  /** Total of the listed credits; null when no course on the path lists any. */
  credits: number | null;
  /** Courses that list no credits. */
  creditsUnlisted: number;
  /** Total of the known course hours; null when no course has hours. */
  hours: number | null;
  hoursUnknown: number;
}

export function pathStats(path: EduflexLearningPath): PathStats {
  const targets = targetSkills(path);
  const met = targets.filter((t) => t.state !== 'missing').length;
  const credits = path.courses.map((c) => parseCredits(c.credits));
  const hours = path.courses.map((c) => {
    const match = (c.duration ?? '').match(/(\d+(?:\.\d+)?)\s*hours?/i);
    return match ? Number(match[1]) : null;
  });
  const sum = (values: (number | null)[]) =>
    values.some((v) => v !== null) ? values.reduce<number>((total, v) => total + (v ?? 0), 0) : null;
  return {
    courses: path.courses.map((c) => c.label),
    targets,
    met,
    percentMet: targets.length ? Math.round((met / targets.length) * 100) : 0,
    credits: sum(credits),
    creditsUnlisted: credits.filter((c) => c === null).length,
    hours: sum(hours),
    hoursUnknown: hours.filter((h) => h === null).length,
  };
}
