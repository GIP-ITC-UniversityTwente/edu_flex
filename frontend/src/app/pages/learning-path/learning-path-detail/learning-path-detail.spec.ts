import { provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { provideLearningPath } from 'spacesuite-learning-path-vis-lib';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { CareerRoute } from '../../../models';
import { StorageService } from '../../../services/storage.service';
import { LearningPathDetailPage, withExtractedSkills } from './learning-path-detail';

describe('LearningPathDetailPage', () => {
  let component: LearningPathDetailPage;
  let fixture: ComponentFixture<LearningPathDetailPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LearningPathDetailPage],
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
        provideLearningPath(),
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(LearningPathDetailPage);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});

describe('withExtractedSkills', () => {
  const route = (learningPath: object | undefined): CareerRoute =>
    ({ id: '1', learningPath, current_skills: ['SQL'], target_skills: ['GIS'] }) as unknown as CareerRoute;

  it('fills in the extracted skills from the saved route for older paths', () => {
    const path = withExtractedSkills(route({ label: 'P', courses: [], concepts: [] }));
    expect(path?.current_skills).toEqual(['SQL']);
    expect(path?.target_skills).toEqual(['GIS']);
  });

  it('keeps the skills the path already carries', () => {
    const path = withExtractedSkills(route({ label: 'P', courses: [], concepts: [], current_skills: [], target_skills: ['Radar'] }));
    expect(path?.current_skills).toEqual([]);
    expect(path?.target_skills).toEqual(['Radar']);
  });

  it('is null without a path', () => {
    expect(withExtractedSkills(route(undefined))).toBeNull();
    expect(withExtractedSkills(null)).toBeNull();
  });
});

describe('LearningPathDetailPage progress (D38)', () => {
  let component: LearningPathDetailPage;
  let http: HttpTestingController;
  let storage: StorageService;

  const route = (id: string, extra: Partial<CareerRoute> = {}): CareerRoute =>
    ({
      id, sourceTitle: '', targetTitle: 'T',
      learningPath: { label: 'P', description: 'd', concepts: [], courses: [{ label: 'A' }, { label: 'B' }] },
      ...extra,
    }) as unknown as CareerRoute;

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      imports: [LearningPathDetailPage],
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
        provideLearningPath(),
      ],
    });
    const fixture = TestBed.createComponent(LearningPathDetailPage);
    component = fixture.componentInstance;
    http = TestBed.inject(HttpTestingController);
    storage = TestBed.inject(StorageService);
  });

  afterEach(() => {
    http.verify();
    localStorage.clear();
  });

  it('tracks a path made while logged out in local storage', () => {
    storage.setRoutesData([route('local-1')]);
    component.loadPath('local-1');
    http.expectOne('/api/v1/paths/local-1').flush({ msg: 'Not found' }, { status: 404, statusText: 'Not Found' });
    expect(component.canTrack()).toBeTrue();

    component.onProgress(['B']);
    expect(component.drawnPath()!.courses.map((c) => c.completed)).toEqual([false, true]);
    expect(storage.getRouteById('local-1')?.completed_courses).toEqual(['B']);
  });

  it('saves the owner\'s ticks through the API', () => {
    component.loadPath('7');
    http.expectOne('/api/v1/paths/7').flush(route('7', { completed_courses: ['A'] }));
    expect(component.canTrack()).toBeTrue();
    expect(component.completed()).toEqual(['A']);

    component.onProgress(['A', 'B']);
    const req = http.expectOne('/api/v1/paths/7/progress');
    expect(req.request.method).toBe('PUT');
    expect(req.request.body).toEqual({ completed_courses: ['A', 'B'] });
    req.flush({ completed_courses: ['A', 'B'] });
    expect(component.completed()).toEqual(['A', 'B']);
    expect(component.progressSaving()).toBeFalse();
  });

  it('puts the ticks back when saving fails', () => {
    component.loadPath('7');
    http.expectOne('/api/v1/paths/7').flush(route('7', { completed_courses: [] }));
    component.onProgress(['A']);
    http.expectOne('/api/v1/paths/7/progress')
      .flush({ error: 'Saving progress failed. Please try again.' }, { status: 500, statusText: 'Error' });
    expect(component.completed()).toEqual([]);
    expect(component.progressMessage()).toContain('Saving progress failed');
  });

  it('shows no progress on someone else\'s public path', () => {
    component.loadPath('8');
    http.expectOne('/api/v1/paths/8').flush(route('8'));
    expect(component.canTrack()).toBeFalse();
    component.onProgress(['A']);
    expect(component.completed()).toEqual([]);
    expect(component.drawnPath()!.courses[0].completed).toBeUndefined();
  });
});
