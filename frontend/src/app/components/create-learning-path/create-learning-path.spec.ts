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

  it('fills both fields from an example, ready to generate', () => {
    component.clarification.set('Which job?');
    const example = component.examples[0];
    component.useExample(example);
    expect(component.currentJobDescription()).toBe(example.current);
    expect(component.targetJobDescription()).toBe(example.target);
    expect(component.clarification()).toBeNull();
    expect(component.canGenerate()).toBeTrue();
  });

  it('offers each example as a button', () => {
    component.activeMode.set('generate');
    fixture.detectChanges();
    const labels = [...(fixture.nativeElement as HTMLElement).querySelectorAll('button')].map((b) => b.textContent?.trim());
    for (const example of component.examples) expect(labels).toContain(example.label);
  });
});
