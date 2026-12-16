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
    { label: 'Programming basics', difficulty: 'unknown', conceptIds: [], credits: '' },
    { label: 'Intro to GIS', difficulty: 'unknown', conceptIds: ['c1', 'c2'], credits: '2,5 EC' },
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
    expect(text).toContain('knowledge covered after this path');
    expect(text).toContain('What we read from your description');
    expect(text).toContain('Statistics');
    const steps = [...(fixture.nativeElement as HTMLElement).querySelectorAll('ol li')].map((li) => li.textContent ?? '');
    expect(steps[0]).toContain('Programming basics');
    expect(steps[0]).toContain('no EC listed');
    expect(steps[0]).toContain('prepares you for a later course');
    expect(steps[1]).toContain('Intro to GIS');
    expect(steps[1]).toContain('2.5 EC');
    expect(steps[1]).toContain('teaches GIS, Python');
  });

  it('names the course a bridge course prepares for, when the path says', () => {
    render(path({
      courses: [
        { label: 'Programming basics', difficulty: 'unknown', conceptIds: [], unlocks: 'Intro to GIS' },
        { label: 'Intro to GIS', difficulty: 'unknown', conceptIds: ['c1', 'c2'], unlocks: null },
      ],
    }));
    const steps = [...(fixture.nativeElement as HTMLElement).querySelectorAll('ol li')].map((li) => li.textContent ?? '');
    expect(steps[0]).toContain('prepares you for Intro to GIS');
    expect(steps[1]).toContain('teaches GIS, Python');
    expect(steps[1]).not.toContain('prepares you for');
  });

  it('shows both when a bridge course also teaches target skills', () => {
    render(path({
      courses: [
        { label: 'Intro to GIS', difficulty: 'unknown', conceptIds: ['c1'], unlocks: 'Advanced GIS' },
        { label: 'Advanced GIS', difficulty: 'unknown', conceptIds: ['c2'], unlocks: null },
      ],
    }));
    const steps = [...(fixture.nativeElement as HTMLElement).querySelectorAll('ol li')]
      .map((li) => (li.textContent ?? '').replace(/\s+/g, ' '));
    expect(steps[0]).toContain('teaches GIS \u00b7 prepares you for Advanced GIS');
    expect(steps[1]).toContain('teaches Python');
    expect(steps[1]).not.toContain('prepares you for');
  });

  it('works for older saved paths without extracted skills', () => {
    const text = (render(path({ current_skills: undefined, target_skills: undefined })).textContent ?? '').replace(/\s+/g, ' ');
    expect(component.targets().map((t) => t.state)).toEqual(['covered', 'covered', 'missing']);
    expect(text).toContain('2 of 3');
    expect(text).not.toContain('What we read from your description');
  });

  it('totals the credits and counts courses without any', () => {
    const text = (render(path()).textContent ?? '').replace(/\s+/g, ' ');
    expect(component.totals()).toEqual({ credits: '2.5', unlisted: 1 });
    expect(text).toContain('2.5 EC in total (1 course lists no credits)');
  });

  it('leaves credits out on paths saved before they were kept', () => {
    const old = path();
    old.courses.forEach((c) => delete c.credits);
    const text = render(old).textContent ?? '';
    expect(component.totals()).toBeNull();
    expect(text).not.toContain('EC');
  });

  it('says so when no current skills were found', () => {
    expect(render(path({ current_skills: [] })).textContent).toContain('None found');
  });

  describe('corrections (D37)', () => {
    const editable = () => path({ learner_text: 'I am a hydrologist' });
    const buttons = () => [...(fixture.nativeElement as HTMLElement).querySelectorAll('button')];
    const button = (text: string) => buttons().find((b) => b.textContent?.replace(/\s+/g, ' ').trim().startsWith(text))!;

    it('offers no controls unless the page allows it and the path has the learner text', () => {
      render(editable());
      expect(component.canCorrect()).toBeFalse();
      fixture.componentRef.setInput('editable', true);
      render(path());
      expect(component.canCorrect()).toBeFalse();
      expect(buttons().length).toBe(0);
    });

    it('collects known skills and course marks, then asks for a rebuild', () => {
      fixture.componentRef.setInput('editable', true);
      render(editable());
      const emitted: unknown[] = [];
      component.rebuild.subscribe((c) => emitted.push(c));
      expect(button('Statistics')).toBeUndefined(); // already had: nothing to correct
      button('Radar').click();
      buttons().find((b) => b.getAttribute('aria-label') === 'I have done Programming basics')!.click();
      buttons().find((b) => b.getAttribute('aria-label') === 'Remove Intro to GIS')!.click();
      fixture.detectChanges();
      expect(fixture.nativeElement.textContent).toContain('3 corrections');
      button('Rebuild path').click();
      expect(emitted).toEqual([
        { known_skills: ['Radar'], excluded_courses: ['Intro to GIS'], completed_courses: ['Programming basics'] },
      ]);
    });

    it('unmarks on a second click, and clears', () => {
      fixture.componentRef.setInput('editable', true);
      render(editable());
      component.markCourse('Intro to GIS', 'done');
      component.markCourse('Intro to GIS', 'done');
      component.toggleKnown('Radar');
      expect(component.correctionCount()).toBe(1);
      component.clearCorrections();
      expect(component.correctionCount()).toBe(0);
    });

    it('forgets corrections when another path is shown', () => {
      fixture.componentRef.setInput('editable', true);
      render(editable());
      component.toggleKnown('Radar');
      render(editable());
      expect(component.correctionCount()).toBe(0);
    });

    it('shows why a rebuild gave no new path', () => {
      fixture.componentRef.setInput('editable', true);
      fixture.componentRef.setInput('rebuildMessage', 'None of our courses teach the skills. Your path was not changed.');
      expect(render(editable()).textContent).toContain('Your path was not changed.');
    });
  });

  it('renders nothing without a path', () => {
    expect(render(null).textContent?.trim()).toBe('');
  });
});
