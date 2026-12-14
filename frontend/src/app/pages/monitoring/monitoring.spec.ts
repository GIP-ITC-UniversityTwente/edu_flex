import { provideZonelessChangeDetection } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';

import { MonitoringPage } from './monitoring';
import { MonitoringStats, MonitoringSummary } from '../../models';

const stats = (over: Partial<MonitoringStats> = {}): MonitoringStats => ({
  requests: 40, failed: 2, failed_share: 0.05, duration_ms_p50: 2400, duration_ms_p95: 7100,
  llm_ms_p50: 1500, llm_ms_p95: 3200, llm_calls: 52, prompt_tokens: 30000, completion_tokens: 6000,
  tokens_per_request: 900, ...over,
});

const SUMMARY: MonitoringSummary = {
  window: { days: 7, from: '2026-12-07T12:00:00Z', to: '2026-12-14T12:00:00Z' },
  totals: stats(),
  routes: { 'generate.stream': stats({ requests: 35 }), 'skills.course': stats({ requests: 5, tokens_per_request: null }) },
  daily: [{ date: '2026-12-14', ...stats() }],
  outcomes: { ok: 36, profile_failed: 2, bad_request: 2 },
  path_status: { ok: 30, no_change: 3 },
  follow_up: {},
  logged_in_share: 0.6,
  feedback: { up: 3, down: 1, down_share: 0.25, with_reason: 1 },
};

describe('MonitoringPage (D47)', () => {
  let http: HttpTestingController;

  const open = () => {
    TestBed.configureTestingModule({
      imports: [MonitoringPage],
      providers: [provideZonelessChangeDetection(), provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    });
    http = TestBed.inject(HttpTestingController);
    const fixture = TestBed.createComponent(MonitoringPage);
    fixture.detectChanges();
    return fixture;
  };

  afterEach(() => http.verify());

  it('loads the last 7 days and shows the numbers', async () => {
    const fixture = open();
    http.expectOne((r) => r.url === '/api/api/admin/metrics' && r.params.get('days') === '7').flush(SUMMARY);
    await fixture.whenStable();
    fixture.detectChanges();
    const text = (fixture.nativeElement as HTMLElement).textContent!.replace(/\s+/g, ' ');
    expect(text).toContain('40');
    expect(text).toContain('5%');
    expect(text).toContain('2.4 s');
    expect(text).toContain('Generate (home, drawer, follow-ups)');
    expect(text).toContain('Course skill suggestions');
    expect(text).toContain('3 thumbs up, 1 thumbs down (25% down)');
    expect(text).toContain('profile_failed');
    expect(text).toContain('Mon 14 Dec'); // a date-only string is read as that local day
  });

  it('reloads for another window', async () => {
    const fixture = open();
    http.expectOne((r) => r.params.get('days') === '7').flush(SUMMARY);
    fixture.componentInstance.pick(30);
    http.expectOne((r) => r.url === '/api/api/admin/metrics' && r.params.get('days') === '30').flush(SUMMARY);
    expect(fixture.componentInstance.days()).toBe(30);
  });

  it("shows the backend's refusal for non-admins", async () => {
    const fixture = open();
    http.expectOne('/api/api/admin/metrics?days=7').flush(
      { error: 'Only admins can see the monitoring summary.' }, { status: 403, statusText: 'Forbidden' });
    await fixture.whenStable();
    fixture.detectChanges();
    expect((fixture.nativeElement as HTMLElement).textContent).toContain('Only admins can see the monitoring summary.');
  });

  it('says so when there are no requests', async () => {
    const fixture = open();
    http.expectOne((r) => r.params.get('days') === '7').flush({ ...SUMMARY, totals: stats({ requests: 0 }) });
    await fixture.whenStable();
    fixture.detectChanges();
    expect((fixture.nativeElement as HTMLElement).textContent).toContain('No requests in this window yet.');
  });
});
