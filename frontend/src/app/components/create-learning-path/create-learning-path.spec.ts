import { ComponentFixture, TestBed } from '@angular/core/testing';

import { CreateLearningPath } from './create-learning-path';

describe('CreateLearningPath', () => {
  let component: CreateLearningPath;
  let fixture: ComponentFixture<CreateLearningPath>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CreateLearningPath]
    })
    .compileComponents();

    fixture = TestBed.createComponent(CreateLearningPath);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
