import { HttpErrorResponse } from '@angular/common/http';
import { Concept, LearningPath } from 'spacesuite-learning-path-vis-lib';
import { CareerRoute, EduflexCourse, EduflexLearningPath, GenerateStatus, PlotResponse } from '../models';
import * as uuid from 'uuid';

/**
 * A readable message for a failed request. The backend answers errors as
 * `{error, reason}` (older routes use `{msg}`); 429 carries `Retry-After`.
 */
export const apiErrorMessage = (err: unknown, fallback: string): string => {
  if (!(err instanceof HttpErrorResponse)) return fallback;
  if (err.status === 0) return 'Cannot reach the server. Check your connection and try again.';
  if (err.status === 429) {
    const seconds = Number(err.headers?.get('Retry-After'));
    return seconds > 0
      ? `Too many attempts. Please wait ${seconds} seconds and try again.`
      : 'Too many attempts. Please wait a moment and try again.';
  }
  const body = err.error;
  if (body && typeof body === 'object') {
    const text = body.error ?? body.msg ?? body.message;
    if (typeof text === 'string' && text.trim()) return text;
  }
  return fallback;
};

/** Model busy or slow (503 model_unavailable, 504 model_timeout): the same request may work later. */
export const isRetryableError = (err: unknown): boolean =>
  err instanceof HttpErrorResponse && (err.status === 503 || err.status === 504);

/** Message for a 200 reply that has no path, or null when there is a path to show. */
export const emptyPathMessage = (response: PlotResponse): string | null => {
  const status: GenerateStatus = response.status ?? (response.trajectory.length ? 'ok' : 'no_matching_courses');
  switch (status) {
    case 'no_learning_goal':
      return 'We could not find a learning goal in your description.';
    case 'no_matching_courses':
      return 'None of our courses teach the skills you are aiming for yet.';
    case 'no_change':
      return 'Nothing to change in your path.';
    default:
      return response.trajectory.length ? null : 'No courses matched your description.';
  }
};

/**
 * The number of credits in a catalogue text such as "5 EC" or "2,5 EC" (Dutch
 * decimal comma), or null when none is listed.
 */
export const parseCredits = (text: string | null | undefined): number | null => {
  const match = (text ?? '').match(/\d+(?:[.,]\d+)?/);
  return match ? Number(match[0].replace(',', '.')) : null;
};

export const getConceptByName =(concepts: Concept[], name: string): Concept | null => {
  return concepts.find((c) => c.label === name) ?? null;
};

export const getPathFromLLMResponse = (response: PlotResponse): EduflexLearningPath => {
  const concepts: Concept[] = response.skills_covered.map((c) => {
    return { id: uuid.v4(), label: c, description: c };
  });
  const courses: EduflexCourse[] = [];

  response.trajectory.forEach((course) => {
    const conceptIds: string[] = [];
    course.covered_skills.forEach((c) => {
      const concept = getConceptByName(concepts, c);
      if (concept !== null && concept.id) {
        conceptIds.push(concept.id);
      }
    });
    courses.push({
      id: uuid.v4(),
      label: course.title,
      description: course.description,
      // Unknown hours (no credits listed) stay empty, so the course card shows none.
      duration: course.duration == null ? undefined : `${course.duration} hours`,
      difficulty: 'unknown',
      uri: course.uri ?? course.url,
      organization: course.organization ?? undefined,
      conceptIds: conceptIds,
      skills: course.skills_gained,
      assumed_background: course.assumed_background ?? [],
      unlocks: course.unlocks ?? null,
      credits: course.credits ?? '',
    } as EduflexCourse);
  });

  const id = uuid.v4();
  const learningPath: EduflexLearningPath = {
    id: id,
    label: response.title,
    description: response.description,
    uri: `/learning-paths/${id}`,
    courses: courses,
    concepts: concepts,
    skills_missing: response.skills_missing ?? [],
    current_skills: response.current_skills ?? [],
    target_skills: response.target_skills ?? [],
    learner_text: response.learner_text,
    level: response.level ?? null,
    trace_id: response.trace_id ?? null,
  };
  return learningPath;
};

/** A route (what POST /paths and local storage keep) for a /generate or /generate/refine reply. */
export const routeFromResponse = (
  response: PlotResponse,
  sourceTitle: string,
  targetTitle: string,
): CareerRoute => {
  const learningPath = getPathFromLLMResponse(response);
  // A course without listed credits has no hours (null, F33); it adds nothing to the total.
  const duration = response.trajectory.reduce((sum, seg) => sum + (seg.duration ?? 0), 0);
  const sparklines = response.trajectory.map((r) => (duration ? (r.duration ?? 0) / duration : 0));
  return {
    id: learningPath.id ?? uuid.v4(),
    sourceTitle,
    targetTitle,
    difficulty: 'moderate',
    durationHours: duration,
    hoursPerWeek: 8,
    milestoneCount: learningPath.courses.length,
    sparkline: sparklines,
    learningPath,
    current_skills: response.current_skills,
    skills_covered: response.skills_covered,
    target_skills: response.target_skills,
  };
};

export const getTotalDuration =(learningPath: LearningPath): string | undefined => {
  let totalHours = 0;
  learningPath.courses.forEach((course) => {
    // Assuming duration is in the format "X weeks" or "Y days" or "Z hours" or "N months"
    const duration = course.duration || '';
    const match = duration.match(/(\d+)\s*(week|day|hour|month)s?/i);
    if (match) {
      const value = parseInt(match[1], 10);
      const unit = match[2].toLowerCase();
      switch (unit) {
        case 'hour':
          totalHours += value;
          break;
        case 'day':
          totalHours += value * 8; // Assuming 1 day = 8 hours
          break;
        case 'week':
          totalHours += value * 40; // Assuming 1 week = 40 hours
          break;
        case 'month':
          totalHours += value * 160; // Assuming 1 month = 160 hours
          break;
      }
    }
  });
  if (totalHours === 0) {
    return undefined;
  }
  // If totalHours is less than 1, return in minutes
  if (totalHours < 1) {
    const totalMinutes = Math.round(totalHours * 60);
    return `${totalMinutes} minutes`;
  }
  // If totalHours is more than 40, return in weeks
  if (totalHours >= 40) {
    const totalWeeks = Math.round(totalHours / 40);
    return `${totalWeeks} week${totalWeeks > 1 ? 's' : ''}`;
  }
  // If totalHours is more than 160, return in months
  if (totalHours >= 160) {
    const totalMonths = Math.round(totalHours / 160);
    return `${totalMonths} month${totalMonths > 1 ? 's' : ''}`;
  }
  // Otherwise, return in hours
  return `${totalHours} hours`;
};

/**
 * The path with each course marked finished or not (D38), in the fields the
 * library draws progress from: `completed`, and `progress` 0 or 100 (its
 * header averages `progress`). A copy: the stored path is not changed.
 */
export function withProgress(path: EduflexLearningPath, completed: readonly string[]): EduflexLearningPath {
  const done = new Set(completed);
  return {
    ...path,
    courses: path.courses.map((course) => ({
      ...course,
      completed: done.has(course.label),
      progress: done.has(course.label) ? 100 : 0,
    })),
  };
}

/** What /generate/stream sent so far (D40): the latest stage, and the result once it came. */
export interface GenerateStreamState {
  stage: string | null;
  result: { status: number; body: unknown } | null;
}

/**
 * Read the NDJSON lines of /generate/stream (D40). Only complete lines
 * count: the last line may still be arriving. Lines that are not JSON are
 * skipped.
 */
export function parseGenerateStream(text: string): GenerateStreamState {
  const state: GenerateStreamState = { stage: null, result: null };
  const complete = text.slice(0, text.lastIndexOf('\n') + 1);
  for (const line of complete.split('\n')) {
    if (!line.trim()) continue;
    let event: { type?: string; stage?: unknown; status?: unknown; body?: unknown };
    try {
      event = JSON.parse(line);
    } catch {
      continue;
    }
    if (event.type === 'stage' && typeof event.stage === 'string') state.stage = event.stage;
    if (event.type === 'result' && typeof event.status === 'number') {
      state.result = { status: event.status, body: event.body };
    }
  }
  return state;
}
