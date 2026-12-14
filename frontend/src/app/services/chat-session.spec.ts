import { provideZonelessChangeDetection } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { HttpErrorResponse, HttpEventType } from '@angular/common/http';

import { ApiService } from './api.service';
import { ChatSessionService } from './chat-session.service';
import { GenerationProgressService } from './generation-progress.service';
import { EduflexLearningPath, PlotResponse } from '../models';

const SESSION_A = 'a'.repeat(32);
const SESSION_B = 'b'.repeat(32);

const reply = (session_id: string | null, title = 'GIS Analyst path'): PlotResponse => ({
  title,
  description: 'd',
  current_skills: [],
  skills_covered: [],
  skills_missing: [],
  target_skills: [],
  trajectory: [],
  status: 'no_matching_courses',
  clarification: null,
  session_id,
});

/** What /generate/stream sends (D40): the stages, then the result line. */
const streamed = (body: unknown, status = 200) =>
  ['reading', 'searching', 'checking', 'building'].map((stage) => JSON.stringify({ type: 'stage', stage })).join('\n') +
  '\n' + JSON.stringify({ type: 'result', status, body }) + '\n';

describe('chat session on /generate', () => {
  let api: ApiService;
  let chat: ChatSessionService;
  let http: HttpTestingController;

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    api = TestBed.inject(ApiService);
    chat = TestBed.inject(ChatSessionService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
    sessionStorage.clear();
  });

  it('sends no session_id at first and remembers the one in the reply', () => {
    api.generateFromDescriptions('surveyor', 'GIS analyst').subscribe();
    const req = http.expectOne('/api/api/generate/stream');
    expect(req.request.body.session_id).toBeUndefined();
    req.flush(streamed(reply(SESSION_A)));
    expect(chat.current()).toEqual({ id: SESSION_A, title: 'GIS Analyst path' });
    expect(JSON.parse(sessionStorage.getItem('eduflex_chat_session')!).id).toBe(SESSION_A);
  });

  it('sends the current session_id and keeps its title', () => {
    chat.use({ id: SESSION_A, title: 'My conversation' });
    api.generateFromDescriptions('surveyor', 'GIS analyst').subscribe();
    const req = http.expectOne('/api/api/generate/stream');
    expect(req.request.body.session_id).toBe(SESSION_A);
    req.flush(streamed(reply(SESSION_A, 'Another path title')));
    expect(chat.current()).toEqual({ id: SESSION_A, title: 'My conversation' });
  });

  it('drops a deleted session and retries once without it', () => {
    chat.use({ id: SESSION_A, title: 'Deleted elsewhere' });
    let result: PlotResponse | undefined;
    api.generateFromDescriptions('surveyor', 'GIS analyst').subscribe((r) => (result = r));

    http
      .expectOne((r) => r.url === '/api/api/generate/stream' && r.body.session_id === SESSION_A)
      .flush(JSON.stringify({ error: 'Chat session not found', reason: 'session_not_found' }),
        { status: 404, statusText: 'Not Found' });
    const retry = http.expectOne((r) => r.url === '/api/api/generate/stream' && r.body.session_id === undefined);
    retry.flush(streamed(reply(SESSION_B)));

    expect(result?.session_id).toBe(SESSION_B);
    expect(chat.currentId()).toBe(SESSION_B);
  });

  it('does not retry other errors', () => {
    chat.use({ id: SESSION_A, title: 'x' });
    let failed = false;
    let error: HttpErrorResponse | undefined;
    api.generateFromDescriptions('a', 'b').subscribe({ error: (e) => ((failed = true), (error = e)) });
    // A model failure arrives as the stream's result line (D40)
    http.expectOne('/api/api/generate/stream').flush(streamed({ error: 'busy', reason: 'model_unavailable' }, 503));
    expect(failed).toBeTrue();
    expect(error?.status).toBe(503);
    expect(error?.error.reason).toBe('model_unavailable');
    expect(chat.currentId()).toBe(SESSION_A);
  });

  it('leaves the session alone for anonymous replies (session_id null)', () => {
    api.generateFromDescriptions('a', 'b').subscribe();
    http.expectOne('/api/api/generate/stream').flush(streamed(reply(null)));
    expect(chat.current()).toBeNull();
  });

  it('keeps the text it sent with the reply, for corrections (D37)', () => {
    let result: PlotResponse | undefined;
    api.generateFromDescriptions('surveyor', 'GIS analyst').subscribe((r) => (result = r));
    http.expectOne('/api/api/generate/stream').flush(streamed(reply(null)));
    expect(result?.learner_text).toBe(api.buildDescription('surveyor', 'GIS analyst'));
  });
});

describe('POST /generate/refine (D37)', () => {
  let api: ApiService;
  let chat: ChatSessionService;
  let http: HttpTestingController;
  const path = {
    label: 'Surveyor to GIS Analyst',
    description: 'From fieldwork to GIS.',
    courses: [],
    concepts: [],
    learner_text: 'I am a surveyor',
    level: 'beginner',
    current_skills: ['Surveying'],
    target_skills: ['GIS'],
  } as EduflexLearningPath;
  const corrections = { known_skills: ['GIS'], excluded_courses: ['Radar'], completed_courses: [] };

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    api = TestBed.inject(ApiService);
    chat = TestBed.inject(ChatSessionService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
    sessionStorage.clear();
  });

  it('sends the path, the learner text and the corrections in the current session', () => {
    chat.use({ id: SESSION_A, title: 'x' });
    api.refinePath(path, corrections).subscribe();
    const req = http.expectOne('/api/api/generate/refine');
    expect(req.request.body).toEqual({
      description: 'I am a surveyor',
      title: 'Surveyor to GIS Analyst',
      summary: 'From fieldwork to GIS.',
      level: 'beginner',
      current_skills: ['Surveying'],
      target_skills: ['GIS'],
      known_skills: ['GIS'],
      excluded_courses: ['Radar'],
      completed_courses: [],
      session_id: SESSION_A,
    });
    req.flush(reply(SESSION_A));
  });

  it('uses the session it is given (history)', () => {
    api.refinePath(path, corrections, SESSION_B).subscribe();
    const req = http.expectOne('/api/api/generate/refine');
    expect(req.request.body.session_id).toBe(SESSION_B);
    req.flush(reply(SESSION_B));
  });
});

describe('POST /generate/stream progress (D40)', () => {
  let api: ApiService;
  let progress: GenerationProgressService;
  let http: HttpTestingController;

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    api = TestBed.inject(ApiService);
    progress = TestBed.inject(GenerationProgressService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('reports each stage as it arrives and clears it at the end', () => {
    let result: PlotResponse | undefined;
    api.generateFromDescriptions('a', 'b').subscribe((r) => (result = r));
    const req = http.expectOne('/api/api/generate/stream');
    expect(req.request.reportProgress).toBeTrue();
    expect(req.request.responseType).toBe('text');
    expect(progress.stage()).toBeNull();

    const partial = (text: string) => req.event({ type: HttpEventType.DownloadProgress, loaded: text.length, partialText: text });
    partial('{"type": "stage", "stage": "reading"}\n{"type": "stage", "sta');
    expect(progress.stage()).toBe('reading'); // a half line does not count
    partial('{"type": "stage", "stage": "reading"}\n{"type": "stage", "stage": "searching"}\n');
    expect(progress.stage()).toBe('searching');

    req.flush(streamed(reply(null, 'Streamed path')));
    expect(result?.title).toBe('Streamed path');
    expect(progress.stage()).toBeNull();
  });

  it('treats a stream without a result as a failure', () => {
    let error: HttpErrorResponse | undefined;
    api.generateFromDescriptions('a', 'b').subscribe({ error: (e) => (error = e) });
    http.expectOne('/api/api/generate/stream').flush('{"type": "stage", "stage": "reading"}\n');
    expect(error?.status).toBe(502);
    expect(error?.error.error).toContain('cut off');
    expect(progress.stage()).toBeNull();
  });

  it('parses JSON errors sent before the stream started', () => {
    let error: HttpErrorResponse | undefined;
    api.generateFromDescriptions('a', 'b').subscribe({ error: (e) => (error = e) });
    http.expectOne('/api/api/generate/stream')
      .flush(JSON.stringify({ error: 'Too long' }), { status: 413, statusText: 'Too Large' });
    expect(error?.status).toBe(413);
    expect(error?.error).toEqual({ error: 'Too long' });
  });
});

describe('follow-up in a conversation (D43)', () => {
  let api: ApiService;
  let chat: ChatSessionService;
  let http: HttpTestingController;

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    api = TestBed.inject(ApiService);
    chat = TestBed.inject(ChatSessionService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
    sessionStorage.clear();
  });

  it('sends only the follow-up text with the given session and makes it current', () => {
    chat.use({ id: SESSION_B, title: 'Other' });
    let result: PlotResponse | undefined;
    api.followUp('Only the radar part.', SESSION_A).subscribe((r) => (result = r));
    const req = http.expectOne('/api/api/generate/stream');
    expect(req.request.body).toEqual({ description: 'Only the radar part.', session_id: SESSION_A });
    req.flush(streamed(reply(SESSION_A, 'Radar path')));
    expect(result?.learner_text).toBe('Only the radar part.');
    expect(chat.currentId()).toBe(SESSION_A);
  });

  it('does not retry without the session when it was deleted', () => {
    let error: HttpErrorResponse | undefined;
    api.followUp('More advanced, please.', SESSION_A).subscribe({ error: (e) => (error = e) });
    http
      .expectOne('/api/api/generate/stream')
      .flush(JSON.stringify({ error: 'Chat session not found', reason: 'session_not_found' }),
        { status: 404, statusText: 'Not Found' });
    expect(error?.status).toBe(404);
    expect(error?.error.reason).toBe('session_not_found');
  });
});
