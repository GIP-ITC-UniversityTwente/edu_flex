import { provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { CareerRoute } from '../../../models';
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
