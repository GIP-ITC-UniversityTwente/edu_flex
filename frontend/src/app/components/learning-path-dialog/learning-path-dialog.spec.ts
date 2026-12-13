import { provideZonelessChangeDetection } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { LearningPathDialog } from './learning-path-dialog';

describe('LearningPathDialog', () => {
  let component: LearningPathDialog;
  let fixture: ComponentFixture<LearningPathDialog>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LearningPathDialog],
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
        { provide: MatDialogRef, useValue: { close: () => undefined } },
        { provide: MAT_DIALOG_DATA, useValue: { occupationalProfiles: [] } },
      ],
    })
    .compileComponents();

    fixture = TestBed.createComponent(LearningPathDialog);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
