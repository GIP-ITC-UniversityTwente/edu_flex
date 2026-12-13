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
import { Course, ProfileUploadRequest } from '../../models';
import { ApiService } from '../../services/api.service';
import { OccupationalProfile } from '../../utils/interfaces';
import { ToastService } from '../../components/toast/toast.service';
type SkillsInputMode = 'manual' | 'ai';
type SourceMode = 'file' | 'form';

@Component({
  selector: 'app-profile-form-drawer',
  standalone: true,
  imports: [ReactiveFormsModule],
  templateUrl: './profile-form-drawer.component.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ProfileFormDrawerComponent {
  readonly toast = inject(ToastService);

  /** Controlled from the parent: whether the drawer is visible. */
  readonly open = input<boolean>(false);

  readonly profile = input<OccupationalProfile | null>(null);

  readonly closed = output<void>();
  readonly saved = output<OccupationalProfile>();
  readonly uploaded = output<ProfileUploadRequest>();

  protected readonly isEditMode = computed(() => this.profile() !== null);

  private readonly fb = inject(FormBuilder);
  private readonly apiService = inject(ApiService);
  private readonly destroyRef = inject(DestroyRef);

  protected readonly sourceMode = signal<SourceMode>('form');

  // ── Upload mode ───────────────────────────────────────────────────────────
  isDragOver = signal(false);
  uploadedFile = signal<File | null>(null);
  uploadError = signal<string | null>(null);

  uploadWarnings = signal<string[]>([]);

  /** Whether the skills/prerequisites fields are filled in by hand or via the LLM endpoint. */
  protected readonly skillsMode = signal<SkillsInputMode>('manual');
  protected readonly isGenerating = signal(false);
  protected readonly generationError = signal<string | null>(null);

  protected readonly form = this.fb.nonNullable.group({
    title: ['', [Validators.required, Validators.minLength(2)]],
    description: ['', [Validators.required, Validators.minLength(5)]],
    skills: ['', [Validators.required, Validators.minLength(5)]],
    is_public: [false, [Validators.required]],
  });

  constructor() {
    // Reset the form (and the AI panel) every time the drawer is (re)opened.
    effect(() => {
      if (this.open()) {
        const existing = this.profile();

        this.form.reset({
          title: existing?.title ?? '',
          description: existing?.description ?? '',
          skills: existing?.skills?.join(', ') ?? '',
          is_public: existing?.is_public ?? false,
        });
        this.skillsMode.set('manual');
        this.generationError.set(null);
        this.isGenerating.set(false);
      }
    });
  }

  protected get title() {
    return this.form.controls.title;
  }

  protected get description() {
    return this.form.controls.description;
  }

  protected get skills() {
    return this.form.controls.skills;
  }

  protected get is_public() {
    return this.form.controls.is_public;
  }

  protected close(): void {
    this.closed.emit();
    this.uploadedFile.set(null);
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

  protected setSourceMode(mode: SourceMode): void {
    this.sourceMode.set(mode);
    this.generationError.set(null);
  }

  protected sourceModeClasses(mode: SourceMode): string {
    return this.sourceMode() === mode
      ? 'bg-[#1E3A5F] text-white'
      : 'text-slate-500 hover:bg-slate-100';
  }

  onDragOver(event: DragEvent) {
    event.preventDefault();
    this.isDragOver.set(true);
  }

  onDragLeave() {
    this.isDragOver.set(false);
  }

  onDrop(event: DragEvent) {
    event.preventDefault();
    this.isDragOver.set(false);
    const file = event.dataTransfer?.files[0];
    if (file) {
      this.processFile(file);
    }
  }

  private processFile(file: File) {
    this.uploadError.set(null);

    if (!file.name.endsWith('.json')) {
      this.uploadError.set('Please upload a valid .json file.');
      return;
    }

    this.uploadedFile.set(file);
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const json = JSON.parse(e.target?.result as string);
        const profiles = Array.isArray(json) ? json : [json];

        // Client-side validation check for warnings
        this.uploadWarnings.set([]);
        profiles.forEach((profile: any, index: number) => {
          if (!profile.title) {
            this.uploadWarnings().push(
              `Profile at index ${index} is missing the required 'title' field.`,
            );
          }

          if (!profile.description) {
            this.uploadWarnings().push(
              `Profile at index ${index} is missing the required 'description' field.`,
            );
          }
        });
      } catch {
        this.toast.warning('Invalid JSON structure. Please check the file format.');
        this.uploadedFile.set(null);
      }
    };
    reader.readAsText(file);
  }

  clearUpload() {
    this.uploadedFile.set(null);
    this.uploadError.set(null);
    this.uploadWarnings.set([]);
  }

  onFileSelected(event: any): void {
    const file = event.target?.files[0];
    this.uploadedFile.set(file ?? null);
    this.uploadWarnings.set([]);
    if (file) {
      this.processFile(file);
    }
  }

  onUpload(): void {
    if (!this.uploadedFile()) {
      this.toast.warning('Please select a JSON file first.');
      return;
    }

    const request: ProfileUploadRequest = {
      file: this.uploadedFile()!,
    };

    this.uploaded.emit(request);
    this.uploadedFile.set(null);
  }

  /** Calls the LLM-backed endpoint to suggest skills and prerequisites from the title/description. */
  protected generateSuggestions(): void {
    const { title, description } = this.form.getRawValue();

    if (!title.trim()) {
      this.generationError.set('Add a title first so the suggestions have something to work from.');
      return;
    }

    this.isGenerating.set(true);
    this.generationError.set(null);

    this.apiService
      .suggestProfileSkills({
        label: title.trim(),
        description: description.trim() || undefined,
      })
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (result) => {
          this.form.patchValue({
            skills: result.skills.join(', '),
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
    const existing = this.profile();
    const profile: OccupationalProfile = {
      ...(existing?.id ? { id: existing.id } : {}),
      title: raw.title.trim(),
      description: raw.description.trim() || undefined,
      skills: this.toList(raw.skills.trim()),
      is_public: raw.is_public,
    };

    this.saved.emit(profile);
  }

  private toList(value: string): string[] | undefined {
    const list = value
      .split(',')
      .map((v) => v.trim())
      .filter(Boolean);
    return list.length ? list : undefined;
  }
}
