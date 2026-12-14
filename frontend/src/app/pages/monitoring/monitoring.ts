import { Component, inject, OnInit, signal } from '@angular/core';
import { DatePipe, DecimalPipe, KeyValuePipe, PercentPipe } from '@angular/common';

import { ApiService } from '../../services/api.service';
import { MonitoringSummary } from '../../models';
import { apiErrorMessage } from '../../utils/utils';

/** Windows an admin can pick, in days (the backend allows 1 to 90). */
export const MONITORING_WINDOWS = [1, 7, 30, 90] as const;

/** Readable names for the routes in `request_metric` (D47). */
export const ROUTE_LABELS: Record<string, string> = {
  generate: 'Generate (JSON)',
  'generate.stream': 'Generate (home, drawer, follow-ups)',
  refine: 'Rebuild with corrections',
  'skills.course': 'Course skill suggestions',
  'skills.profile': 'Profile skill suggestions',
};

/**
 * Monitoring summary for admins (D47): requests, failures, latency, model
 * tokens and path feedback over a chosen window, from `GET /api/admin/metrics`.
 * Non-admins get the backend's 403 as a message.
 */
@Component({
  selector: 'app-monitoring-page',
  standalone: true,
  imports: [DatePipe, DecimalPipe, KeyValuePipe, PercentPipe],
  templateUrl: './monitoring.html',
})
export class MonitoringPage implements OnInit {
  private readonly api = inject(ApiService);

  readonly windows = MONITORING_WINDOWS;
  readonly days = signal<number>(7);
  readonly summary = signal<MonitoringSummary | null>(null);
  readonly loading = signal(false);
  readonly error = signal<string | null>(null);

  ngOnInit(): void {
    this.load();
  }

  pick(days: number): void {
    if (days === this.days()) return;
    this.days.set(days);
    this.load();
  }

  load(): void {
    this.loading.set(true);
    this.error.set(null);
    this.api.getMonitoringSummary(this.days()).subscribe({
      next: (summary) => {
        this.summary.set(summary);
        this.loading.set(false);
      },
      error: (err) => {
        this.summary.set(null);
        this.error.set(apiErrorMessage(err, 'The monitoring summary could not be loaded.'));
        this.loading.set(false);
      },
    });
  }

  routeLabel(route: string): string {
    return ROUTE_LABELS[route] ?? route;
  }

  /** Keep the backend's order (most frequent first) in keyvalue loops. */
  readonly keepOrder = () => 0;
}
