import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ProfileDetailPage } from './profile-detail';

describe('ProfileDetailPage', () => {
  let component: ProfileDetailPage;
  let fixture: ComponentFixture<ProfileDetailPage>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ProfileDetailPage],
    }).compileComponents();

    fixture = TestBed.createComponent(ProfileDetailPage);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
