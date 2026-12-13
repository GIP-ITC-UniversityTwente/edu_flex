import { provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';
import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';

import { CareerRoute } from '../../../models';
import { StorageService } from '../../../services/storage.service';
import { LearningPathComparePage } from './learning-path-compare';

const route = (id: string, courses: string[], extra: object = {}): CareerRoute =>
  ({
    id, sourceTitle: 'Surveyor', targetTitle: 'Analyst ' + id,
    learningPath: {
      label: 'P' + id, description: 'd', concepts: [{ id: 'c', label: 'GIS' }], skills_missing: [],
      target_skills: ['GIS', 'SQL'],
      courses: courses.map((label) => ({ label, credits: '5 EC', duration: '140 hours' })),
      ...extra,
    },
  }) as unknown as CareerRoute;

describe('LearningPathComparePage (D41)', () => {
  let http: HttpTestingController;

  const open = (params: Record<string, string>) => {
    TestBed.configureTestingModule({
      imports: [LearningPathComparePage],
      providers: [
        provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([]),
        { provide: ActivatedRoute, useValue: { queryParamMap: of(convertToParamMap(params)) } },
      ],
    });
    http = TestBed.inject(HttpTestingController);
    const fixture = TestBed.createComponent(LearningPathComparePage);
    fixture.detectChanges();
    return fixture;
  };

  afterEach(() => {
    http.verify();
    localStorage.clear();
  });

  it('shows both paths with totals and marks shared courses', async () => {
    const fixture = open({ a: '1', b: 'local-2' });
    http.expectOne('/api/api/paths/1').flush(route('1', ['Intro to GIS', 'SQL basics']));
    // A path made while logged out comes from local storage, like on the detail page
    TestBed.inject(StorageService).setRoutesData([route('local-2', ['Intro to GIS', 'Radar', 'Field work'])]);
    http.expectOne('/api/api/paths/local-2').flush({}, { status: 404, statusText: 'Not Found' });
    await fixture.whenStable();
    fixture.detectChanges();

    const el: HTMLElement = fixture.nativeElement;
    const sides = fixture.componentInstance.sides()!;
    expect(sides.map((s) => s.title)).toEqual(['Surveyor → Analyst 1', 'Surveyor → Analyst local-2']);
    expect(sides.map((s) => [s.stats.courses.length, s.stats.credits, s.stats.hours])).toEqual([[2, 10, 280], [3, 15, 420]]);
    expect(el.textContent).toContain('1 course is on both paths.');
    expect(el.querySelectorAll('li span.rounded').length).toBe(2); // "on both", once per side
    expect(el.textContent).toContain('2 of 2 (100%)');
  });

  it('asks for two different paths', () => {
    const fixture = open({ a: '1', b: '1' });
    expect(fixture.nativeElement.textContent).toContain('Pick two different paths');
  });

  it('says when a path cannot be found', async () => {
    const fixture = open({ a: '1', b: '9' });
    http.expectOne('/api/api/paths/1').flush(route('1', ['A']));
    http.expectOne('/api/api/paths/9').flush({}, { status: 403, statusText: 'Forbidden' });
    await fixture.whenStable();
    fixture.detectChanges();
    expect(fixture.nativeElement.textContent).toContain('could not be found');
  });
});
