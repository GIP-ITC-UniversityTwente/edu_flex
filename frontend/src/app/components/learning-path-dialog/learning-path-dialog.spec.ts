import { ComponentFixture, TestBed } from '@angular/core/testing';

import { LearningPathDialog } from './learning-path-dialog';

describe('LearningPathDialog', () => {
  let component: LearningPathDialog;
  let fixture: ComponentFixture<LearningPathDialog>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LearningPathDialog]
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
