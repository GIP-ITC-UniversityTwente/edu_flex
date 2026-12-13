import { ComponentFixture, TestBed } from '@angular/core/testing';

import { LearningPathDetailPage } from './learning-path-detail';

describe('LearningPathDetailPage', () => {
  let component: LearningPathDetailPage;
  let fixture: ComponentFixture<LearningPathDetailPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LearningPathDetailPage],
    }).compileComponents();

    fixture = TestBed.createComponent(LearningPathDetailPage);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
