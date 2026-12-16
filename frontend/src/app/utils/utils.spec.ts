import { HttpErrorResponse, HttpHeaders } from '@angular/common/http';
import { EduflexLearningPath, PlotResponse } from '../models';
import {
  apiErrorMessage,
  emptyPathMessage,
  getPathFromLLMResponse,
  isRetryableError,
  parseCredits,
  parseGenerateStream,
  withProgress,
} from './utils';

const reply = (overrides: Partial<PlotResponse> = {}): PlotResponse => ({
  title: 'Path',
  description: 'A path',
  current_skills: [],
  skills_covered: ['GIS'],
  skills_missing: ['Remote sensing'],
  target_skills: ['GIS', 'Remote sensing'],
  trajectory: [
    {
      title: 'Intro to GIS',
      description: 'd',
      aim: 'a',
      skills_gained: ['GIS'],
      covered_skills: ['GIS'],
      credits: '5 EC',
      duration: 140,
      uri: 'https://example.org',
      organization: 'ITC',
      assumed_background: ['computer experience'],
    },
  ],
  status: 'ok',
  clarification: null,
  ...overrides,
});

describe('apiErrorMessage', () => {
  it('reads the {error} body the backend sends', () => {
    const err = new HttpErrorResponse({
      status: 503,
      error: { error: 'The model is unavailable.', reason: 'model_unavailable' },
    });
    expect(apiErrorMessage(err, 'fallback')).toBe('The model is unavailable.');
  });

  it('falls back to the older {msg} body', () => {
    const err = new HttpErrorResponse({ status: 401, error: { msg: 'Bad credentials' } });
    expect(apiErrorMessage(err, 'fallback')).toBe('Bad credentials');
  });

  it('says how long to wait on 429', () => {
    const err = new HttpErrorResponse({
      status: 429,
      headers: new HttpHeaders({ 'Retry-After': '42' }),
      error: { error: 'Too many requests', reason: 'rate_limited' },
    });
    expect(apiErrorMessage(err, 'fallback')).toContain('42 seconds');
  });

  it('uses the fallback for a body without text, and for non-HTTP errors', () => {
    expect(apiErrorMessage(new HttpErrorResponse({ status: 500, error: '<html>' }), 'fb')).toBe('fb');
    expect(apiErrorMessage(new Error('x'), 'fb')).toBe('fb');
  });
});

describe('isRetryableError', () => {
  it('is true only for 503 and 504', () => {
    expect(isRetryableError(new HttpErrorResponse({ status: 503 }))).toBeTrue();
    expect(isRetryableError(new HttpErrorResponse({ status: 504 }))).toBeTrue();
    expect(isRetryableError(new HttpErrorResponse({ status: 502 }))).toBeFalse();
    expect(isRetryableError(new HttpErrorResponse({ status: 400 }))).toBeFalse();
  });
});

describe('emptyPathMessage', () => {
  it('is null when there is a path', () => {
    expect(emptyPathMessage(reply())).toBeNull();
  });

  it('explains each empty status', () => {
    expect(emptyPathMessage(reply({ status: 'no_learning_goal', trajectory: [] }))).toContain(
      'learning goal',
    );
    expect(emptyPathMessage(reply({ status: 'no_matching_courses', trajectory: [] }))).toContain(
      'None of our courses',
    );
    expect(emptyPathMessage(reply({ status: 'no_change', trajectory: [] }))).toContain('Nothing to change');
  });

  it('treats an empty trajectory without status as no path', () => {
    expect(emptyPathMessage(reply({ status: undefined, trajectory: [] }))).not.toBeNull();
  });
});

describe('getPathFromLLMResponse', () => {
  it('keeps skills_missing and each step’s assumed_background', () => {
    const path = getPathFromLLMResponse(reply());
    expect(path.skills_missing).toEqual(['Remote sensing']);
    expect(path.courses[0].assumed_background).toEqual(['computer experience']);
  });

  it('keeps which course a bridge step unlocks, and null for other or older steps', () => {
    const base = reply().trajectory[0];
    const path = getPathFromLLMResponse(reply({
      trajectory: [{ ...base, title: 'Intro Programming', covered_skills: [], unlocks: 'Radar' },
                   { ...base, title: 'Radar', unlocks: null }, { ...base, title: 'Old step' }],
    }));
    expect(path.courses.map((c) => c.unlocks)).toEqual(['Radar', null, null]);
  });

  it('keeps the trace id, so feedback can refer to the path (D39)', () => {
    expect(getPathFromLLMResponse(reply({ trace_id: 'a'.repeat(32) })).trace_id).toBe('a'.repeat(32));
    expect(getPathFromLLMResponse(reply()).trace_id).toBeNull();
  });

  it('keeps the skills the model read, so saved paths have them', () => {
    const path = getPathFromLLMResponse(reply({ current_skills: ['Python'] }));
    expect(path.current_skills).toEqual(['Python']);
    expect(path.target_skills).toEqual(['GIS', 'Remote sensing']);
  });

  it('keeps each course’s credits text', () => {
    expect(getPathFromLLMResponse(reply()).courses[0].credits).toBe('5 EC');
    const none = reply();
    none.trajectory[0].credits = null;
    expect(getPathFromLLMResponse(none).courses[0].credits).toBe('');
  });

  it('shows hours, and leaves them empty when no credits are listed (F33)', () => {
    expect(getPathFromLLMResponse(reply()).courses[0].duration).toBe('140 hours');
    const unknown = reply();
    unknown.trajectory[0].duration = null;
    expect(getPathFromLLMResponse(unknown).courses[0].duration).toBeUndefined();
  });

  it('carries the course uri and organization, and reads an older url as the uri', () => {
    const course = getPathFromLLMResponse(reply()).courses[0];
    expect(course.uri).toBe('https://example.org');
    expect(course.organization).toBe('ITC');
    const old = reply();
    old.trajectory[0] = { ...old.trajectory[0], uri: null, url: 'https://old.example.org' };
    expect(getPathFromLLMResponse(old).courses[0].uri).toBe('https://old.example.org');
  });
});

describe('parseCredits', () => {
  it('reads whole and decimal-comma credits', () => {
    expect(parseCredits('5 EC')).toBe(5);
    expect(parseCredits('2,5 EC')).toBe(2.5);
    expect(parseCredits('0 EC')).toBe(0);
  });

  it('is null when no credits are listed', () => {
    expect(parseCredits('')).toBeNull();
    expect(parseCredits(null)).toBeNull();
    expect(parseCredits(undefined)).toBeNull();
  });
});

describe('withProgress (D38)', () => {
  const path = {
    label: 'P', description: 'd', concepts: [],
    courses: [{ label: 'A', completed: true, progress: 100 }, { label: 'B' }],
  } as unknown as EduflexLearningPath;

  it('marks exactly the ticked courses, in the fields the library reads', () => {
    const drawn = withProgress(path, ['B']);
    expect(drawn.courses.map((c) => [c.completed, c.progress])).toEqual([[false, 0], [true, 100]]);
  });

  it('leaves the stored path unchanged', () => {
    withProgress(path, []);
    expect(path.courses[1].completed).toBeUndefined();
    expect(path.courses[0].progress).toBe(100);
  });
});

describe('parseGenerateStream (D40)', () => {
  const stage = (s: string) => JSON.stringify({ type: 'stage', stage: s });

  it('keeps the latest complete stage', () => {
    expect(parseGenerateStream('')).toEqual({ stage: null, result: null });
    expect(parseGenerateStream(`${stage('reading')}\n${stage('searching')}\n`).stage).toBe('searching');
    expect(parseGenerateStream(`${stage('reading')}\n{"type": "stage", "sta`).stage).toBe('reading');
  });

  it('reads the result line and skips lines that are not JSON', () => {
    const text = `${stage('reading')}\nnot json\n${JSON.stringify({ type: 'result', status: 503, body: { reason: 'x' } })}\n`;
    expect(parseGenerateStream(text).result).toEqual({ status: 503, body: { reason: 'x' } });
  });
});
