import { provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { of } from 'rxjs';
import { Course } from 'spacesuite-learning-path-vis-lib';

import { CoursesPage } from './courses';
import { ApiService } from '../../services/api.service';
import { CourseRequest, CourseResponse } from '../../models';

describe('CoursesPage', () => {
  let component: CoursesPage;
  let fixture: ComponentFixture<CoursesPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CoursesPage],
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(CoursesPage);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  describe('saving the course form (F35)', () => {
    const formCourse = {
      id: '7', label: 'Intro to GIS', description: 'What learners can do afterwards.', uri: 'https://example.org',
      duration: '5', difficulty: 'beginner', skills: ['GIS'], prerequisite_skills: [], is_public: false,
      organization: 'ITC',
    } as unknown as Course;
    // onCourseSaved is protected: the drawer calls it with the form's values
    const save = (course: Course) => (component as unknown as { onCourseSaved(c: Course): void }).onCourseSaved(course);

    it('sends the difficulty and organization when adding', () => {
      const api = TestBed.inject(ApiService);
      const add = spyOn(api, 'addCourse').and.returnValue(of({} as CourseResponse));
      save(formCourse);
      const sent: CourseRequest = add.calls.mostRecent().args[0];
      expect(sent.difficulty).toBe('beginner');
      expect(sent.organization).toBe('ITC');
    });

    it('sends the difficulty when editing', () => {
      const api = TestBed.inject(ApiService);
      const update = spyOn(api, 'updateCourse').and.returnValue(of({} as CourseResponse));
      (component as unknown as { openEditDrawer(c: Course): void }).openEditDrawer(formCourse);
      save({ ...formCourse, difficulty: 'advanced' } as Course);
      expect(update.calls.mostRecent().args[0]).toBe('7');
      expect(update.calls.mostRecent().args[1].difficulty).toBe('advanced');
    });
  });
});
