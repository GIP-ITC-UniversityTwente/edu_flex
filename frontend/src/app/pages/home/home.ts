import { CommonModule } from '@angular/common';
import { Component, computed, inject, OnDestroy, OnInit, signal } from '@angular/core';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import * as uuid from 'uuid';
import { Course, LearningPath, ThemeService } from 'spacesuite-learning-path-vis-lib';
import { RightDrawerComponent } from '../../components/right-drawer-component/right-drawer-component';
import { FormsModule } from '@angular/forms';
import {
  CreateLearningPathComponent,
  GeneratedPath,
} from '../../components/create-learning-path/create-learning-path';
import { CreationMode, OccupationalProfile } from '../../utils/interfaces';
import {
  CareerRoute,
  Difficulty,
  GenerationState,
  PlotResponse,
  User,
  Waypoint,
} from '../../models';
import { ApiService } from '../../services/api.service';
import {
  SearchableSelectComponent,
  SelectOption,
} from '../../components/select-component/select-component';
import {
  apiErrorMessage,
  emptyPathMessage,
  getPathFromLLMResponse,
  isRetryableError,
} from '../../utils/utils';
import { StorageService } from '../../services/storage.service';
import { Router, RouterModule } from '@angular/router';
import { AuthService } from '../../services/auth.service';
import { ChatSessionService } from '../../services/chat-session.service';
import { Subscription } from 'rxjs';

interface Point {
  x: number;
  y: number;
}

interface PositionedWaypoint extends Waypoint, Point {}

@Component({
  selector: 'app-home-page',
  imports: [
    CommonModule,
    RightDrawerComponent,
    CreateLearningPathComponent,
    ReactiveFormsModule,
    SearchableSelectComponent,
    FormsModule,
    RouterModule,
  ],
  templateUrl: './home.html',
  styleUrl: './home.scss',
})
export class HomePage implements OnInit {
  readonly apiService = inject(ApiService);
  readonly themeService = inject(ThemeService);
  readonly storageService = inject(StorageService);
  readonly router = inject(Router);

  protected readonly title = signal('EduFlex Application');

  readonly authService = inject(AuthService);
  readonly chatSession = inject(ChatSessionService);

  currentUser$ = this.authService.currentUser$;

  courses = signal<Course[]>([]);
  profiles = signal<OccupationalProfile[]>([]);

  drawerOpen = signal(false);

  sourceProfileControl = new FormControl<OccupationalProfile[]>([]);
  targetProfileControl = new FormControl<OccupationalProfile | null>(null);
  skills = computed<SelectOption<OccupationalProfile>[]>(() => {
    return this.profiles().map((profile, i) => {
      return {
        label: profile.title,
        value: {
          id: profile.id,
          title: profile.title,
          description: profile.description,
          skills: profile.skills,
        },
        description: profile.description,
      };
    });
  });

  makeTag = (term: string): SelectOption<OccupationalProfile> => ({
    label: term,
    value: { id: crypto.randomUUID(), title: term, description: term },
  });

  sourceRole = signal('Data Analyst');
  targetRole = signal('ML Engineer');
  generationState = signal<GenerationState>('idle');

  /** Why the last request gave no path, or failed; shown under the plotter card. */
  generationMessage = signal<string | null>(null);
  /** Follow-up question from the backend when it found no learning goal. */
  clarification = signal<string | null>(null);
  /** True when the last failure may go away on retry (model busy or slow). */
  canRetry = signal(false);

  readonly isGenerating = computed(() => this.generationState() === 'generating');
  canPlot = () =>
    (this.sourceProfileControl.value?.length ?? 0) > 0 && this.targetProfileControl.value !== null;

  // ---- hero trail illustration ------------------------------------------
  // In production, replace this with the waypoints array from the agent's
  // LearningPathResponse once a path has been generated.
  heroWaypoints = signal<Waypoint[]>([
    { order: 1, skill: 'Python for ML' },
    { order: 2, skill: 'Statistics' },
    { order: 3, skill: 'Model design' },
    { order: 4, skill: 'MLOps basics' },
    { order: 5, skill: 'Capstone build' },
  ]);

  // Cubic bezier control points for the trail path, viewBox 980x190.
  private readonly p0: Point = { x: 40, y: 140 };
  private readonly p1: Point = { x: 260, y: 10 };
  private readonly p2: Point = { x: 680, y: 210 };
  private readonly p3: Point = { x: 930, y: 50 };

  readonly basecamp = computed(() => this.p0);
  readonly summit = computed(() => this.p3);

  readonly trailPath = computed(
    () =>
      `M${this.p0.x},${this.p0.y} C${this.p1.x},${this.p1.y} ${this.p2.x},${this.p2.y} ${this.p3.x},${this.p3.y}`,
  );

  // Waypoint dots are sampled along the same curve so they always sit on
  // the line, however many waypoints a given path has.
  readonly waypointPositions = computed<PositionedWaypoint[]>(() => {
    const waypoints = this.heroWaypoints();
    const n = waypoints.length;
    return waypoints.map((wp, i) => {
      const t = (i + 1) / (n + 1);
      return { ...wp, ...this.pointOnCurve(t) };
    });
  });

  career_routes = signal<CareerRoute[]>([]);

  // can pass real generated routes in; falls back to demo data for preview.
  featuredRoutes = () => {
    return this.career_routes().slice(0, 6);
  };

  readonly difficultyLabel: Record<Difficulty, string> = {
    steady: 'Steady trail',
    moderate: 'Moderate climb',
    strenuous: 'Strenuous ascent',
  };

  readonly difficultyClass: Record<Difficulty, string> = {
    steady: 'bg-[#EFEAF6] text-[#6A5A9E]',
    moderate: 'bg-[#EAF1EC] text-[#2F6E66]',
    strenuous: 'bg-[#F7E9E3] text-[#C9603F]',
  };

  readonly modes: { id: CreationMode; label: string; icon: string; description: string }[] = [
    {
      id: 'generate',
      label: 'Describe Profile',
      icon: 'sparkles',
      description: 'Generate from your own job descriptions',
    },
    {
      id: 'select',
      label: 'Browse Profiles',
      icon: 'grid',
      description: 'Pick from stored occupational profiles',
    },
  ];

  ngOnInit() {
    this.loadOccupationalProfiles();
    this.loadCourses();

    this.loadPaths();
  }

  // ---- interactions ---------------------------------------------------
  onSourceInput(value: string): void {
    this.sourceRole.set(value);
  }

  onTargetInput(value: string): void {
    this.targetRole.set(value);
  }

  swapRoles(): void {
    const current = this.sourceRole();
    this.sourceRole.set(this.targetRole());
    this.targetRole.set(current);
  }

  private pointOnCurve(t: number): Point {
    const { p0, p1, p2, p3 } = this;
    const mt = 1 - t;
    const x = mt ** 3 * p0.x + 3 * mt ** 2 * t * p1.x + 3 * mt * t ** 2 * p2.x + t ** 3 * p3.x;
    const y = mt ** 3 * p0.y + 3 * mt ** 2 * t * p1.y + 3 * mt * t ** 2 * p2.y + t ** 3 * p3.y;
    return { x: Math.round(x), y: Math.round(y) };
  }

  getRoute(
    response: PlotResponse,
    sourceTitles = this.sourceProfileControl.value!.map((prof) => prof.title).join(', '),
    targetTitle = this.targetProfileControl.value!.title,
  ): CareerRoute {
    const learningPath: LearningPath = getPathFromLLMResponse(response);
    // A course without listed credits has no hours (null, F33); it adds nothing to the total.
    const duration = response.trajectory.reduce((sum, seg) => sum + (seg.duration ?? 0), 0);
    const sparklines = response.trajectory.map((r) => (duration ? (r.duration ?? 0) / duration : 0));
    const hoursPerWeek = 8;
    const route: CareerRoute = {
      id: learningPath.id ?? uuid.v4(),
      sourceTitle: sourceTitles,
      targetTitle: targetTitle,
      difficulty: 'moderate',
      durationHours: duration,
      hoursPerWeek: hoursPerWeek,
      milestoneCount: learningPath.courses.length,
      sparkline: sparklines,
      learningPath: learningPath,
      current_skills: response.current_skills,
      skills_covered: response.skills_covered,
      target_skills: response.target_skills,
    };
    return route;
  }

  private startGeneration(): void {
    this.generationState.set('generating');
    this.generationMessage.set(null);
    this.clarification.set(null);
    this.canRetry.set(false);
  }

  /** Shows why there is no path and returns true, or returns false when the reply has a path. */
  private handleEmptyPath(response: PlotResponse): boolean {
    const message = emptyPathMessage(response);
    if (message === null) return false;
    this.generationState.set('idle');
    this.generationMessage.set(message);
    this.clarification.set(response.clarification ?? null);
    return true;
  }

  private handleError(error: unknown, fallback: string): void {
    this.generationState.set('error');
    this.canRetry.set(isRetryableError(error));
    // Shown in the plotter card only; a toast would repeat it.
    this.generationMessage.set(apiErrorMessage(error, fallback));
    console.error(error);
  }

  /**
   * Opens a generated route: saved through POST /paths when logged in,
   * kept in local storage when anonymous.
   */
  private keepAndOpen(route: CareerRoute, save: boolean): void {
    if (!save) {
      this.career_routes.set([...this.career_routes(), route]);
      this.storageService.setRoutesData(this.career_routes());
      this.generationState.set('success');
      this.router.navigate(['/learning-paths/' + route.id]);
      return;
    }
    this.apiService.addPath(route).subscribe({
      next: (savedPath) => {
        this.career_routes.set([...this.career_routes(), savedPath]);
        this.generationState.set('success');
        this.router.navigate(['/learning-paths/' + savedPath.id]);
      },
      error: (error) => this.handleError(error, 'The path was generated but could not be saved.'),
    });
  }

  private generate(save: boolean): void {
    if (!this.canPlot() || this.isGenerating()) return;

    this.startGeneration();

    this.apiService
      .generateFromProfiles(this.sourceProfileControl.value!, this.targetProfileControl.value!)
      .subscribe({
        next: (response) => {
          if (this.handleEmptyPath(response)) return;
          this.keepAndOpen(this.getRoute(response), save);
        },
        error: (error) => this.handleError(error, 'Generating the path failed. Please try again.'),
      });
  }

  /** Anonymous: generate and keep the path in local storage. */
  plotPath(): void {
    this.generate(false);
  }

  /** Logged in: generate and save the path; an empty path is not saved. */
  savePath(): void {
    this.generate(true);
  }

  /** The drawer form produced a path: close it and open the path like the plotter does. */
  onDrawerPathGenerated(event: GeneratedPath): void {
    this.closeDrawer();
    this.startGeneration();
    const route = this.getRoute(event.response, event.sourceTitle, event.targetTitle);
    this.keepAndOpen(route, this.authService.isLoggedInSnapshot());
  }

  sparklinePath(points: number[]): string {
    const width = 260;
    const height = 46;
    const step = width / (points.length - 1);
    return points
      .map(
        (value, i) =>
          `${i === 0 ? 'M' : 'L'}${Math.round(i * step)},${Math.round(height - value * height)}`,
      )
      .join(' ');
  }

  onCreateLearningPath(lp: LearningPath) {}

  loadCourses(): void {
    // Fetch courses from the apiService and initialize the courses
    this.apiService.getCourses().subscribe({
      next: (fetchedCourses) => {
        this.courses.set(
          fetchedCourses.map((course: any) => {
            let duration = null;
            const credits = course.credits;
            if (credits) {
              const stringMatches = credits.match(/\d+/g) || [];
              const numbers = stringMatches.map(Number);
              if (numbers.length > 0) {
                duration = `${numbers.slice(0, 2).join('.') * 28} hours`;
              }
            }
            return {
              id: uuid.v4(),
              label: course.course_title,
              uri: course.course_URI,
              description: course.abstract,
              difficulty: 'intermediate',
              duration: duration,
              learning_objectives: course.learning_outcomes,
              organization: course.organization,
            };
          }) as Course[],
        );
      },
      error: (error) => {
        console.error('Failed to load courses:', error);
        this.courses.set([]);
      },
    });
  }

  loadOccupationalProfiles() {
    this.apiService.getOccupationalProfiles().subscribe({
      next: (fetchedProfiles) => {
        this.profiles.set(
          fetchedProfiles.map((profile: any) => ({
            id: uuid.v4(),
            title: profile.title,
            description: profile.description,
            skills: profile.skills,
          })) as OccupationalProfile[],
        );
      },
      error: (error) => {
        console.error('Failed to load occupational profiles:', error);
        this.profiles.set([]);
      },
    });
  }

  loadPaths() {
    this.apiService.getPaths().subscribe({
      next: (paths) => {
        if (paths.length > 0) {
          this.career_routes.set(paths);
        } else {
          this.career_routes.set(this.storageService.getRoutesData() ?? []);
        }
      },
      error: (response) => {
        console.log('Failed to load paths: ' + (response.error?.msg ?? ''));
        this.career_routes.set(this.storageService.getRoutesData() ?? []);
      },
    });
  }

  onProfileCreated(option: SelectOption<OccupationalProfile>): void {
    // e.g. persist the new skill to the backend here.
    console.log('New skill created:', option);
  }

  openDrawer() {
    this.drawerOpen.set(true);
  }
  closeDrawer() {
    this.drawerOpen.set(false);
  }
}
