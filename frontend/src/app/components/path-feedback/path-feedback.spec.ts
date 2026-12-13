import { provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { EduflexLearningPath } from '../../models';
import { PathFeedbackComponent } from './path-feedback';

const TRACE = '0123456789abcdef0123456789abcdef';
const ID = 'f'.repeat(32);

const path = (trace_id: string | null = TRACE) =>
  ({
    label: 'Flood mapper', description: 'd', concepts: [], trace_id, learner_text: 'I am a hydrologist.',
    courses: [{ label: 'Earth Observation' }, { label: 'SAR Basics' }],
  }) as unknown as EduflexLearningPath;

describe('PathFeedbackComponent (D39)', () => {
  let fixture: ComponentFixture<PathFeedbackComponent>;
  let http: HttpTestingController;
  let el: HTMLElement;

  const render = (p = path(), key: string | null = 'route-1') => {
    fixture.componentRef.setInput('path', p);
    fixture.componentRef.setInput('pathKey', key);
    fixture.detectChanges();
  };
  const button = (text: string) =>
    Array.from(el.querySelectorAll<HTMLButtonElement>('button')).find((b) => b.textContent!.includes(text))!;

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      imports: [PathFeedbackComponent],
      providers: [provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    fixture = TestBed.createComponent(PathFeedbackComponent);
    http = TestBed.inject(HttpTestingController);
    el = fixture.nativeElement;
  });

  afterEach(() => {
    http.verify();
    localStorage.clear();
  });

  it('sends a first rating with what was rated, then remembers it', () => {
    render();
    expect(el.querySelector('textarea')).toBeNull();
    button('Not useful').click();
    const req = http.expectOne('/api/api/feedback');
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({
      rating: -1, reason: null, trace_id: TRACE, course_titles: ['Earth Observation', 'SAR Basics'],
      target_title: 'Flood mapper', learner_text: 'I am a hydrologist.',
    });
    req.flush({ id: ID });
    fixture.detectChanges();
    expect(button('Not useful').getAttribute('aria-pressed')).toBe('true');
    expect(el.querySelector('label')?.textContent).toContain('What is wrong');
    expect(JSON.parse(localStorage.getItem(`path_feedback:${TRACE}`)!)).toEqual({ id: ID, rating: -1, reason: null });
  });

  it('changes the rating and sends a reason by the feedback id', () => {
    localStorage.setItem(`path_feedback:${TRACE}`, JSON.stringify({ id: ID, rating: -1, reason: null }));
    render();
    expect(button('Not useful').getAttribute('aria-pressed')).toBe('true');

    button('Useful').click();
    let req = http.expectOne(`/api/api/feedback/${ID}`);
    expect(req.request.method).toBe('PUT');
    expect(req.request.body).toEqual({ rating: 1, reason: null });
    req.flush({ id: ID });
    fixture.detectChanges();

    const box = el.querySelector('textarea')!;
    box.value = '  Clear order of courses. ';
    box.dispatchEvent(new Event('input'));
    fixture.detectChanges();
    button('Send').click();
    req = http.expectOne(`/api/api/feedback/${ID}`);
    expect(req.request.body).toEqual({ rating: 1, reason: 'Clear order of courses.' });
    req.flush({ id: ID });
    fixture.detectChanges();
    expect(el.querySelector('[role=status]')?.textContent).toContain('Thanks');
    expect(button('Send').disabled).toBeTrue();
  });

  it('does not resend the same rating', () => {
    localStorage.setItem(`path_feedback:${TRACE}`, JSON.stringify({ id: ID, rating: 1, reason: null }));
    render();
    button('Useful').click();
    http.expectNone(() => true);
  });

  it('keys paths without a trace id by the saved route id', () => {
    render(path(null), 'route-9');
    button('Useful').click();
    const req = http.expectOne('/api/api/feedback');
    expect(req.request.body.trace_id).toBeNull();
    req.flush({ id: ID });
    expect(localStorage.getItem('path_feedback:route-9')).not.toBeNull();
  });

  it('shows the error and keeps no choice when sending fails', () => {
    render();
    button('Useful').click();
    http.expectOne('/api/api/feedback').flush({ error: 'Too many attempts.' }, { status: 400, statusText: 'Bad' });
    fixture.detectChanges();
    expect(button('Useful').getAttribute('aria-pressed')).toBe('false');
    expect(el.querySelector('[role=status]')?.textContent).toContain('Too many attempts.');
    expect(localStorage.getItem(`path_feedback:${TRACE}`)).toBeNull();
  });
});
