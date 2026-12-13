import { provideZonelessChangeDetection } from '@angular/core';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { LearningPathListPage } from './learning-path-list';
import { CareerRoute } from '../../../models';

describe('LearningPathListPage', () => {
  let component: LearningPathListPage;
  let fixture: ComponentFixture<LearningPathListPage>;
  let http: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LearningPathListPage],
      providers: [
        provideZonelessChangeDetection(),
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([]),
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(LearningPathListPage);
    component = fixture.componentInstance;
    http = TestBed.inject(HttpTestingController);
    fixture.detectChanges();
  });

  afterEach(() => http.verify());

  it('should create and load the paths', async () => {
    http.expectOne('/api/api/paths').flush([]);
    await fixture.whenStable();
    expect(component).toBeTruthy();
  });

  it('picks at most two paths to compare and links to the comparison (D41)', async () => {
    const route = (id: string) =>
      ({ id, sourceTitle: 'S' + id, targetTitle: 'T' + id, milestoneCount: 1 }) as unknown as CareerRoute;
    http.expectOne('/api/api/paths').flush([route('1'), route('2'), route('3')]);
    await fixture.whenStable();
    fixture.detectChanges();
    const el: HTMLElement = fixture.nativeElement;
    const boxes = () => Array.from(el.querySelectorAll<HTMLInputElement>('input[aria-label^="Compare"]'));
    expect(boxes().length).toBe(3);

    boxes()[0].click();
    fixture.detectChanges();
    expect(el.textContent).toContain('1 of 2 paths picked');
    expect(el.querySelector('a[href*="compare"]')).toBeNull();

    boxes()[2].click();
    fixture.detectChanges();
    expect(component.compareIds()).toEqual(['1', '3']);
    expect(boxes()[1].disabled).toBeTrue();
    expect(el.querySelector('a[href*="compare"]')?.getAttribute('href')).toBe('/learning-paths/compare?a=1&b=3');

    boxes()[0].click();
    fixture.detectChanges();
    expect(component.compareIds()).toEqual(['3']);
    expect(boxes()[1].disabled).toBeFalse();
  });
});
