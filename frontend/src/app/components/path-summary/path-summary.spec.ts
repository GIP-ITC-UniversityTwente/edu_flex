import { provideZonelessChangeDetection } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { EduflexLearningPath } from '../../models';
import { PathSummaryComponent, skillKey } from './path-summary';

const path = (overrides: Partial<EduflexLearningPath> = {}): EduflexLearningPath => ({
  label: 'Path',
  concepts: [
    { id: 'c1', label: 'GIS' },
    { id: 'c2', label: 'Python' },
  ],
  courses: [
    { label: 'Programming basics', difficulty: 'unknown', conceptIds: [] },
    { label: 'Intro to GIS', difficulty: 'unknown', conceptIds: ['c1', 'c2'] },
  ],
  skills_missing: ['Radar'],
  current_skills: ['Statistics'],
  target_skills: ['GIS', 'Python (pandas, numpy)', 'Radar', 'Statistics'],
  ...overrides,
} as EduflexLearningPath);

describe('PathSummaryComponent', () => {
  let fixture: ComponentFixture<PathSummaryComponent>;
  let component: PathSummaryComponent;

  const render = (value: EduflexLearningPath | null): HTMLElement => {
    fixture.componentRef.setInput('path', value);
    fixture.detectChanges();
    return fixture.nativeElement as HTMLElement;
  };

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PathSummaryComponent],
      providers: [provideZonelessChangeDetection()],
    }).compileComponents();
    fixture = TestBed.createComponent(PathSummaryComponent);
    component = fixture.componentInstance;
  });

  it('matches skills without their parenthetical examples, as the backend does', () => {
    expect(skillKey('Python (pandas, numpy)')).toBe('python');
  });

  it('sorts each target skill into had, taught or not covered', () => {
    render(path());
    expect(component.targets()).toEqual([
      { label: 'GIS', state: 'covered' },
      { label: 'Python (pandas, numpy)', state: 'covered' },
      { label: 'Radar', state: 'missing' },
      { label: 'Statistics', state: 'have' },
    ]);
    expect(component.counts()).toEqual({ have: 1, covered: 2, missing: 1 });
    expect(component.percentMet()).toBe(75);
  });

  it('shows the coverage line, the extracted skills and why each course is there', () => {
    const text = (render(path()).textContent ?? '').replace(/\s+/g, ' ');
    expect(text).toContain('3 of 4');
    expect(text).toContain('What we read from your description');
    expect(text).toContain('Statistics');
    expect(text).toContain('Intro to GIS teaches GIS, Python');
    expect(text).toContain('Programming basics prepares you for a later course');
  });

  it('works for older saved paths without extracted skills', () => {
    const text = (render(path({ current_skills: undefined, target_skills: undefined })).textContent ?? '').replace(/\s+/g, ' ');
    expect(component.targets().map((t) => t.state)).toEqual(['covered', 'covered', 'missing']);
    expect(text).toContain('2 of 3');
    expect(text).not.toContain('What we read from your description');
  });

  it('says so when no current skills were found', () => {
    expect(render(path({ current_skills: [] })).textContent).toContain('None found');
  });

  it('renders nothing without a path', () => {
    expect(render(null).textContent?.trim()).toBe('');
  });
});
