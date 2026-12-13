import { provideZonelessChangeDetection } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { ApiService } from './api.service';
import { ChatSessionService } from './chat-session.service';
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
    const req = http.expectOne('/api/api/generate');
    expect(req.request.body.session_id).toBeUndefined();
    req.flush(reply(SESSION_A));
    expect(chat.current()).toEqual({ id: SESSION_A, title: 'GIS Analyst path' });
    expect(JSON.parse(sessionStorage.getItem('eduflex_chat_session')!).id).toBe(SESSION_A);
  });

  it('sends the current session_id and keeps its title', () => {
    chat.use({ id: SESSION_A, title: 'My conversation' });
    api.generateFromDescriptions('surveyor', 'GIS analyst').subscribe();
    const req = http.expectOne('/api/api/generate');
    expect(req.request.body.session_id).toBe(SESSION_A);
    req.flush(reply(SESSION_A, 'Another path title'));
    expect(chat.current()).toEqual({ id: SESSION_A, title: 'My conversation' });
  });

  it('drops a deleted session and retries once without it', () => {
    chat.use({ id: SESSION_A, title: 'Deleted elsewhere' });
    let result: PlotResponse | undefined;
    api.generateFromDescriptions('surveyor', 'GIS analyst').subscribe((r) => (result = r));

    http
      .expectOne((r) => r.url === '/api/api/generate' && r.body.session_id === SESSION_A)
      .flush({ error: 'Chat session not found', reason: 'session_not_found' }, { status: 404, statusText: 'Not Found' });
    const retry = http.expectOne((r) => r.url === '/api/api/generate' && r.body.session_id === undefined);
    retry.flush(reply(SESSION_B));

    expect(result?.session_id).toBe(SESSION_B);
    expect(chat.currentId()).toBe(SESSION_B);
  });

  it('does not retry other errors', () => {
    chat.use({ id: SESSION_A, title: 'x' });
    let failed = false;
    api.generateFromDescriptions('a', 'b').subscribe({ error: () => (failed = true) });
    http
      .expectOne('/api/api/generate')
      .flush({ error: 'busy', reason: 'model_unavailable' }, { status: 503, statusText: 'Unavailable' });
    expect(failed).toBeTrue();
    expect(chat.currentId()).toBe(SESSION_A);
  });

  it('leaves the session alone for anonymous replies (session_id null)', () => {
    api.generateFromDescriptions('a', 'b').subscribe();
    http.expectOne('/api/api/generate').flush(reply(null));
    expect(chat.current()).toBeNull();
  });

  it('keeps the text it sent with the reply, for corrections (D37)', () => {
    let result: PlotResponse | undefined;
    api.generateFromDescriptions('surveyor', 'GIS analyst').subscribe((r) => (result = r));
    http.expectOne('/api/api/generate').flush(reply(null));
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
