import { ChangeDetectionStrategy, Component, computed, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Observable, catchError, forkJoin, of } from 'rxjs';

import { CareerRoute, EduflexLearningPath } from '../../../models';
import { ApiService } from '../../../services/api.service';
import { StorageService } from '../../../services/storage.service';
import { PathStats, pathStats } from '../../../utils/path-stats';
import { formatCredits } from '../../../components/path-summary/path-summary';
import { withExtractedSkills } from '../learning-path-detail/learning-path-detail';

export interface CompareSide {
  id: string;
  title: string;
  path: EduflexLearningPath;
  stats: PathStats;
}

/**
 * Two saved paths side by side (D41): totals (courses, target skills met,
 * credits, hours), the courses in order with the ones on both paths marked,
 * and what each path does with its target skills. Opened from the Learning
 * Paths list as /learning-paths/compare?a=<id>&b=<id>; each path loads like
 * the detail page does (the backend, else local storage).
 */
@Component({
  selector: 'app-learning-path-compare-page',
  imports: [RouterLink],
  templateUrl: './learning-path-compare.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class LearningPathComparePage implements OnInit {
  private readonly route = inject(ActivatedRoute);
  private readonly api = inject(ApiService);
  private readonly storage = inject(StorageService);

  /** The two paths, or null while loading or when they cannot be shown. */
  readonly sides = signal<CompareSide[] | null>(null);
  readonly message = signal<string | null>(null);

  /** Course titles that are on both paths. */
  readonly shared = computed(() => {
    const sides = this.sides();
    if (!sides) return new Set<string>();
    const other = new Set(sides[1].stats.courses);
    return new Set(sides[0].stats.courses.filter((title) => other.has(title)));
  });

  readonly formatCredits = formatCredits;

  ngOnInit(): void {
    this.route.queryParamMap.subscribe((params) => this.load(params.get('a'), params.get('b')));
  }

  private load(a: string | null, b: string | null): void {
    this.sides.set(null);
    this.message.set(null);
    if (!a || !b || a === b) {
      this.message.set('Pick two different paths to compare on the Learning Paths page.');
      return;
    }
    forkJoin([this.loadRoute(a), this.loadRoute(b)]).subscribe(([first, second]) => {
      const sides = [toSide(first), toSide(second)];
      if (sides.some((side) => side === null)) {
        this.message.set('One of the paths could not be found. It may have been deleted or made private.');
        return;
      }
      this.sides.set(sides as CompareSide[]);
    });
  }

  private loadRoute(id: string): Observable<CareerRoute | null> {
    return this.api.getPath(id).pipe(catchError(() => of(this.storage.getRouteById(id))));
  }
}

function toSide(route: CareerRoute | null): CompareSide | null {
  const path = withExtractedSkills(route);
  if (!route || !path) return null;
  const title = route.sourceTitle && route.targetTitle ? `${route.sourceTitle} → ${route.targetTitle}` : path.label;
  return { id: route.id, title, path, stats: pathStats(path) };
}
