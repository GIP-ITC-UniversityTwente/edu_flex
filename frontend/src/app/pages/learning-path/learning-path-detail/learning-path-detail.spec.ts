import { provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { LearningPathDetailPage } from './learning-path-detail';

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
