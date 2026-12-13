import { provideZonelessChangeDetection } from '@angular/core';
import { TestBed } from '@angular/core/testing';

import { GenerationProgressService } from '../../services/generation-progress.service';
import { GenerationProgressComponent } from './generation-progress';

describe('GenerationProgressComponent (D40)', () => {
  it('names the running stage and marks the bars', () => {
    TestBed.configureTestingModule({
      imports: [GenerationProgressComponent],
      providers: [provideZonelessChangeDetection()],
    });
    const progress = TestBed.inject(GenerationProgressService);
    const fixture = TestBed.createComponent(GenerationProgressComponent);
    const el: HTMLElement = fixture.nativeElement;
    fixture.detectChanges();
    expect(el.textContent).toContain('Starting');
    expect(el.getAttribute('role')).toBe('status');

    progress.stage.set('checking');
    fixture.detectChanges();
    expect(el.textContent).toContain('Step 3 of 4: Checking the catalogue covers your goal');
    const bars = Array.from(el.querySelectorAll('[aria-hidden] > span'));
    expect(bars.map((b) => b.classList.contains('opacity-20'))).toEqual([false, false, false, true]);
    expect(bars[2].classList).toContain('animate-pulse');
  });
});
