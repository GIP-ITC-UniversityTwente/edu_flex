import { provideZonelessChangeDetection } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { CreateLearningPathComponent } from './create-learning-path';

describe('CreateLearningPathComponent', () => {
  let component: CreateLearningPathComponent;
  let fixture: ComponentFixture<CreateLearningPathComponent>;
  let http: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CreateLearningPathComponent],
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(CreateLearningPathComponent);
    component = fixture.componentInstance;
    http = TestBed.inject(HttpTestingController);
    await fixture.whenStable();
  });

  afterEach(() => http.verify());

  it('should create without calling the backend', () => {
    expect(component).toBeTruthy();
  });

  it('refuses descriptions that together pass the backend limit', () => {
    component.currentJobDescription.set('x'.repeat(12000));
    component.targetJobDescription.set('y'.repeat(12100));
    expect(component.descriptionTooLong()).toBeTrue();
    expect(component.canGenerate()).toBeFalse();
  });
});
