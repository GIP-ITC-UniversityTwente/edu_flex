import {
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  effect,
  inject,
  computed,
  input,
  output,
  signal,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { CourseDifficulty } from 'spacesuite-learning-path-vis-lib';
import { Course } from '../../models';
import { ApiService } from '../../services/api.service';
type SkillsInputMode = 'manual' | 'ai';

@Component({
  selector: 'app-course-form-drawer',
  standalone: true,
  imports: [ReactiveFormsModule],
  templateUrl: './course-form-drawer.component.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CourseFormDrawerComponent {
  /** Controlled from the parent: whether the drawer is visible. */
  readonly open = input<boolean>(false);

  readonly course = input<Course | null>(null);

  readonly closed = output<void>();
  readonly saved = output<Course>();

  protected readonly isEditMode = computed(() => this.course() !== null);

  private readonly fb = inject(FormBuilder);
  private readonly apiService = inject(ApiService);
  private readonly destroyRef = inject(DestroyRef);

  protected readonly difficulties: CourseDifficulty[] = [
    'unknown',
    'beginner',
    'intermediate',
    'advanced',
  ];

  /** Whether the skills/prerequisites fields are filled in by hand or via the LLM endpoint. */
  protected readonly skillsMode = signal<SkillsInputMode>('manual');
  protected readonly isGenerating = signal(false);
  protected readonly generationError = signal<string | null>(null);

  protected readonly form = this.fb.nonNullable.group({
    label: ['', [Validators.required, Validators.minLength(2)]],
    description: ['', [Validators.required, Validators.minLength(20)]],
    uri: ['', [Validators.required]],
    duration: ['', [Validators.required]],
    difficulty: ['unknown' as CourseDifficulty, Validators.required],
    skills: ['', [Validators.required, Validators.minLength(5)]],
    prerequisite_skills: [''],
    is_public: [false, [Validators.required]],
    organization: ['', [Validators.required, Validators.minLength(2)]],
  });

  constructor() {
    // Reset the form (and the AI panel) every time the drawer is (re)opened.
    effect(() => {
      if (this.open()) {
        console.log(this.course());
        const existing = this.course();
        let credits = '';
        if (existing?.duration) {
          const matches = existing.duration.match(/\d+(\.\d+)?/g);
          const numbers: number[] = matches ? matches.map(Number) : [];
          if (numbers.length > 0) {
            credits = String(numbers[0] / 28);
          }
        }
        this.form.reset({
          label: existing?.label ?? '',
          description: existing?.description ?? '',
          uri: existing?.uri ?? '',
          duration: credits,
          difficulty: existing?.difficulty ?? 'unknown',
          skills: existing?.skills?.join(', ') ?? '',
          prerequisite_skills: existing?.prerequisite_skills?.join(', ') ?? '',
          is_public: existing?.is_public ?? false,
          organization: existing?.organization ?? '',
        });
        this.skillsMode.set('manual');
        this.generationError.set(null);
        this.isGenerating.set(false);
      }
    });
  }

  protected get label() {
    return this.form.controls.label;
  }

  protected get description() {
    return this.form.controls.description;
  }

  protected get uri() {
    return this.form.controls.uri;
  }

  protected get skills() {
    return this.form.controls.skills;
  }

  protected get organization() {
    return this.form.controls.organization;
  }

  protected get is_public() {
    return this.form.controls.is_public;
  }

  protected close(): void {
    this.closed.emit();
  }

  protected setSkillsMode(mode: SkillsInputMode): void {
    this.skillsMode.set(mode);
    this.generationError.set(null);
  }

  protected skillsModeClasses(mode: SkillsInputMode): string {
    return this.skillsMode() === mode
      ? 'bg-[#1E3A5F] text-white'
      : 'text-slate-600 hover:bg-slate-100';
  }

  protected generateSuggestions(): void {
    const { label, description, difficulty } = this.form.getRawValue();

    if (!label.trim()) {
      this.generationError.set('Add a title first so the suggestions have something to work from.');
      return;
    }

    this.isGenerating.set(true);
    this.generationError.set(null);

    this.apiService
      .suggestSkills({
        label: label.trim(),
        description: description.trim() || undefined,
        difficulty,
      })
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (result) => {
          this.form.patchValue({
            skills: result.skills.join(', '),
            prerequisite_skills: result.prerequisite_skills.join(', '),
          });
          this.isGenerating.set(false);
        },
        error: () => {
          this.generationError.set(
            "Couldn't generate suggestions right now. You can try again or fill these in manually.",
          );
          this.isGenerating.set(false);
        },
      });
  }

  protected submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const raw = this.form.getRawValue();
    const existing = this.course();
    const course: Course = {
      ...(existing?.id ? { id: existing.id } : {}),
      ...(existing?.conceptIds ? { conceptIds: existing.conceptIds } : {}),
      label: raw.label.trim(),
      description: raw.description.trim() || undefined,
      uri: raw.uri.trim() || undefined,
      duration: `${raw.duration} EC`,
      difficulty: raw.difficulty,
      skills: this.toList(raw.skills.trim()),
      prerequisite_skills: this.toList(raw.prerequisite_skills.trim()),
      is_public: raw.is_public,
      organization: raw.organization,
    };

    this.saved.emit(course);
  }

  private toList(value: string): string[] | undefined {
    const list = value
      .split(',')
      .map((v) => v.trim())
      .filter(Boolean);
    return list.length ? list : undefined;
  }
}
