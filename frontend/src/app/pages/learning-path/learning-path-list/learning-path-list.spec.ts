import { ComponentFixture, TestBed } from '@angular/core/testing';

import { LearningPathList } from './learning-path-list';

describe('LearningPathList', () => {
  let component: LearningPathList;
  let fixture: ComponentFixture<LearningPathList>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LearningPathList]
    })
    .compileComponents();

    fixture = TestBed.createComponent(LearningPathList);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
