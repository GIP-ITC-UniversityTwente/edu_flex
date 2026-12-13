import { provideZonelessChangeDetection } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { EduflexLearningPath } from '../../models';
import { PathProgressComponent } from './path-progress';

const path = (...labels: string[]) =>
  ({ label: 'P', description: 'd', concepts: [], courses: labels.map((label) => ({ label })) }) as unknown as EduflexLearningPath;

describe('PathProgressComponent (D38)', () => {
  let fixture: ComponentFixture<PathProgressComponent>;
  let el: HTMLElement;

  const render = (completed: string[], labels = ['Earth Observation', 'SAR Basics', 'Flood Mapping']) => {
    fixture.componentRef.setInput('path', path(...labels));
    fixture.componentRef.setInput('completed', completed);
    fixture.detectChanges();
  };
  const boxes = () => Array.from(el.querySelectorAll<HTMLInputElement>('input[type=checkbox]'));

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [PathProgressComponent],
      providers: [provideZonelessChangeDetection()],
    });
    fixture = TestBed.createComponent(PathProgressComponent);
    el = fixture.nativeElement;
  });

  it('counts the finished courses and ticks their boxes', () => {
    render(['SAR Basics']);
    expect(el.textContent).toContain('1 of 3');
    expect(boxes().map((b) => b.checked)).toEqual([false, true, false]);
    expect(el.querySelector('[role=progressbar]')?.getAttribute('aria-valuenow')).toBe('33');
    expect(el.textContent).not.toContain('path complete');
  });

  it('emits the new list in path order', () => {
    render(['Flood Mapping']);
    const emitted: string[][] = [];
    fixture.componentInstance.changed.subscribe((list) => emitted.push(list));
    boxes()[0].click();
    expect(emitted).toEqual([['Earth Observation', 'Flood Mapping']]);
    boxes()[2].click(); // unticking: the input still says Flood Mapping is done
    expect(emitted[1]).toEqual([]);
  });

  it('says when the path is complete', () => {
    render(['Earth Observation', 'SAR Basics', 'Flood Mapping']);
    expect(el.textContent).toContain('3 of 3');
    expect(el.textContent).toContain('path complete');
  });

  it('locks the boxes while saving and shows a message', () => {
    render([]);
    fixture.componentRef.setInput('saving', true);
    fixture.componentRef.setInput('message', 'Saving your progress failed.');
    fixture.detectChanges();
    expect(boxes().every((b) => b.disabled)).toBeTrue();
    expect(el.querySelector('[role=status]')?.textContent).toContain('Saving your progress failed.');
  });

  it('renders nothing for a path without courses', () => {
    render([], []);
    expect(el.querySelector('section')).toBeNull();
  });
});
