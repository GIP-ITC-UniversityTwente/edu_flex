import { CUSTOM_ELEMENTS_SCHEMA, provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';
import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';
import { LearningPathComponent, provideLearningPath } from 'spacesuite-learning-path-vis-lib';

import { ChatSessionDetail, PlotResponse } from '../../models';
import { HistoryPage } from './history';

const SID = 'a'.repeat(32);

const reply = (title: string, trace_id: string | null): PlotResponse => ({
  title,
  description: 'd',
  current_skills: ['Hydrology', 'Python'],
  skills_covered: ['Radar Remote Sensing'],
  skills_missing: [],
  target_skills: ['Radar Remote Sensing'],
  trajectory: [
    {
      title: 'Radar Remote Sensing', description: 'd', aim: 'a', skills_gained: ['Radar Remote Sensing'],
      covered_skills: ['Radar Remote Sensing'], credits: '5 EC', duration: 140, url: '',
    },
  ],
  status: 'ok',
  clarification: null,
  trace_id,
});

const detail = (turns: [string, PlotResponse][]): ChatSessionDetail =>
  ({
    id: SID, title: 'Flood mapping', created_at: '2026-12-14T10:00:00', updated_at: '2026-12-14T10:05:00',
    messages: turns.flatMap(([question, answer], i) => [
      { role: 'user', content: question, created_at: `2026-12-14T10:0${i}:00` },
      { role: 'assistant', content: answer, created_at: `2026-12-14T10:0${i}:00` },
    ]),
  }) as unknown as ChatSessionDetail;

const streamed = (body: unknown, status = 200) =>
  JSON.stringify({ type: 'stage', stage: 'reading' }) + '\n' + JSON.stringify({ type: 'result', status, body }) + '\n';

describe('HistoryPage follow-up and save (D43)', () => {
  let http: HttpTestingController;

  const open = async (savedTraces: string[] = [], sessions: unknown[] = []) => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      imports: [HistoryPage],
      providers: [
        provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([]),
        { provide: ActivatedRoute, useValue: { queryParamMap: of(convertToParamMap({ session: SID })) } },
      ],
    });
    // The path drawing (visualisation library) needs its own config service; not under test here
    TestBed.overrideComponent(HistoryPage, {
      remove: { imports: [LearningPathComponent] },
      add: { schemas: [CUSTOM_ELEMENTS_SCHEMA] },
    });
    http = TestBed.inject(HttpTestingController);
    const fixture = TestBed.createComponent(HistoryPage);
    fixture.detectChanges();
    http.expectOne('/api/api/chat/sessions').flush({ sessions });
    http.expectOne('/api/api/paths').flush(
      savedTraces.map((trace, i) => ({ id: 100 + i, learningPath: { trace_id: trace } })),
    );
    http.expectOne(`/api/api/chat/sessions/${SID}`).flush(
      detail([['I am a hydrologist and want to map floods with radar.', reply('Flood mapping', 't1')]]),
    );
    await fixture.whenStable();
    fixture.detectChanges();
    return fixture;
  };

  afterEach(() => {
    http.verify();
    sessionStorage.clear();
  });

  it('counts paths, not turns, in the conversation list (D45)', async () => {
    const summary = { id: SID, title: 'Flood mapping', created_at: '2026-12-14T10:00:00', updated_at: '2026-12-14T10:05:00' };
    const fixture = await open([], [{ ...summary, turns: 3, paths: 1 }]);
    const item = (fixture.nativeElement as HTMLElement).querySelector('aside li') as HTMLElement;
    expect(item.textContent).toContain('1 path');
    expect(item.textContent).not.toContain('3 paths');
  });

  it('sends a follow-up in the session, then shows the new turn with its path open', async () => {
    const fixture = await open();
    const page = fixture.componentInstance;
    page.onFollowUpInput('  Only the radar part.  ');
    page.sendFollowUp();

    const req = http.expectOne('/api/api/generate/stream');
    expect(req.request.body).toEqual({ description: 'Only the radar part.', session_id: SID });
    req.flush(streamed({ ...reply('Radar only', 't2'), session_id: SID }));

    http.expectOne(`/api/api/chat/sessions/${SID}`).flush(
      detail([
        ['I am a hydrologist and want to map floods with radar.', reply('Flood mapping', 't1')],
        ['Only the radar part.', reply('Radar only', 't2')],
      ]),
    );
    http.expectOne('/api/api/chat/sessions').flush({ sessions: [] });
    await fixture.whenStable();
    fixture.detectChanges();

    expect(page.turns().length).toBe(2);
    expect(page.openTurn()).toBe(1);
    expect(page.followUpText()).toBe('');
    expect(fixture.nativeElement.textContent).toContain('Only the radar part.');
  });

  it('shows the error and keeps the text when sending fails', async () => {
    const fixture = await open();
    const page = fixture.componentInstance;
    page.onFollowUpInput('More advanced.');
    page.sendFollowUp();
    http.expectOne('/api/api/generate/stream').flush(streamed({ error: 'The model is busy.', reason: 'model_unavailable' }, 503));
    fixture.detectChanges();
    expect(page.followUpError()).toContain('busy');
    expect(page.followUpText()).toBe('More advanced.');
    expect(page.sendingFollowUp()).toBeFalse();
  });

  it('does not send an empty follow-up', async () => {
    const fixture = await open();
    fixture.componentInstance.onFollowUpInput('   ');
    fixture.componentInstance.sendFollowUp();
    http.expectNone('/api/api/generate/stream');
    expect(fixture.componentInstance.sendingFollowUp()).toBeFalse();
  });

  it('marks turns already in Learning Paths as saved', async () => {
    const fixture = await open(['t1']);
    const page = fixture.componentInstance;
    expect(page.savedPathId(page.turns()[0])).toBe('100');
    expect(fixture.nativeElement.textContent).toContain('Open in Learning Paths');
    expect(fixture.nativeElement.textContent).not.toContain('Save path');
  });

  it('saves a turn on request and then shows it as saved', async () => {
    const fixture = await open();
    const page = fixture.componentInstance;
    expect(fixture.nativeElement.textContent).toContain('Save path');
    page.savePath(page.turns()[0], 0);

    const req = http.expectOne('/api/api/paths');
    expect(req.request.method).toBe('POST');
    expect(req.request.body.sourceTitle).toBe('Hydrology, Python');
    expect(req.request.body.targetTitle).toBe('Flood mapping');
    expect(req.request.body.learningPath.trace_id).toBe('t1');
    req.flush({ id: 7 });
    fixture.detectChanges();

    expect(page.savedPathId(page.turns()[0])).toBe('7');
    expect(fixture.nativeElement.textContent).toContain('Open in Learning Paths');
  });
});

describe('HistoryPage layout with a path open', () => {
  let http: HttpTestingController;

  afterEach(() => {
    http.verify();
    sessionStorage.clear();
  });

  it('does not make the page wider than the screen when a long path is shown', async () => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      imports: [HistoryPage],
      providers: [
        provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([]),
        // As in app.config.ts: the real drawing, with its 300 px course cards
        provideLearningPath({ cardWidth: 300, arrowWidth: 44 }),
        { provide: ActivatedRoute, useValue: { queryParamMap: of(convertToParamMap({ session: SID })) } },
      ],
    });
    http = TestBed.inject(HttpTestingController);
    const fixture = TestBed.createComponent(HistoryPage);
    const host: HTMLElement = fixture.nativeElement;
    host.style.display = 'block';
    host.style.width = '1000px';
    fixture.detectChanges();
    const long = reply('Long path', 't9');
    long.trajectory = Array.from({ length: 5 }, (_, i) => ({ ...long.trajectory[0], title: `Course ${i + 1}` }));
    http.expectOne('/api/api/chat/sessions').flush({ sessions: [] });
    http.expectOne('/api/api/paths').flush([]);
    http.expectOne(`/api/api/chat/sessions/${SID}`).flush(detail([['A long request', long]]));
    await fixture.whenStable();
    fixture.componentInstance.togglePath(0);
    fixture.detectChanges();
    await fixture.whenStable();
    await new Promise((r) => setTimeout(r, 50));

    const section = host.querySelector('section') as HTMLElement;
    expect(section.scrollWidth).toBeLessThanOrEqual(section.clientWidth);
  });
});
