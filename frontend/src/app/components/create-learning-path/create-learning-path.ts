import {
  Component,
  signal,
  computed,
  inject,
  Output,
  ChangeDetectionStrategy,
  EventEmitter,
  Input,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { Course, LearningPath } from 'spacesuite-learning-path-vis-lib';
import { CreationMode, OccupationalProfile } from '../../utils/interfaces';
import { OccupationalProfile_DATA } from '../../static/data';
import { ApiService } from '../../services/api.service';
import { PlotResponse } from '../../models';
import { getPathFromLLMResponse } from '../../utils/utils';
import { response } from 'express';

@Component({
  selector: 'app-create-learning-path-component',
  imports: [CommonModule, FormsModule],
  templateUrl: './create-learning-path.html',
  styleUrl: './create-learning-path.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class CreateLearningPathComponent {
  private readonly apiService = inject(ApiService);

  // { id: 'upload', label: 'Upload JSON',  icon: 'upload', description: 'Import an existing learning path file',}

  @Input() modes: { id: CreationMode; label: string; icon: string; description: string }[] = [];
  @Input() profiles: OccupationalProfile[] = [];

  @Output() addLearningPathEvent = new EventEmitter<LearningPath>();

  activeMode = signal<CreationMode>('generate');

  // ── Upload mode ───────────────────────────────────────────────────────────
  isDragOver = signal(false);
  uploadedFile = signal<File | null>(null);
  uploadError = signal<string | null>(null);
  parsedPath = signal<LearningPath | null>(null);

  // ── Generate mode ─────────────────────────────────────────────────────────
  currentJobDescription = signal('');
  targetJobDescription = signal('');
  isGenerating = signal(false);
  generatedPath = signal<LearningPath | null>(null);
  generationError = signal<string | null>(null);

  // ── Select mode ───────────────────────────────────────────────────────────
  // profiles: OccupationalProfile[] = OccupationalProfile_DATA;
  selectedSource = signal<OccupationalProfile | null>(null);
  selectedTarget = signal<OccupationalProfile | null>(null);
  profileFilter = signal('');
  isLoadingSelected = signal(false);
  selectedPath = signal<LearningPath | null>(null);

  filteredProfiles = computed(() => {
    const q = this.profileFilter().toLowerCase();
    return this.profiles.filter(
      (p) =>
        p.title.toLowerCase().includes(q) ||
        p.category?.toLowerCase().includes(q) ||
        p.skills?.some((s) => s.toLowerCase().includes(q)),
    );
  });

  canGenerate = computed(
    () =>
      this.currentJobDescription().trim().length > 10 &&
      this.targetJobDescription().trim().length > 10,
  );

  canSelectGenerate = computed(
    () => this.selectedSource() !== null && this.selectedTarget() !== null,
  );

  activePath = computed(() => {
    if (this.activeMode() === 'upload') return this.parsedPath();
    if (this.activeMode() === 'generate') return this.generatedPath();
    return this.selectedPath();
  });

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
    if (file) this.processFile(file);
  }

  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    if (file) this.processFile(file);
  }

  private processFile(file: File) {
    this.uploadError.set(null);
    this.parsedPath.set(null);

    if (!file.name.endsWith('.json')) {
      this.uploadError.set('Please upload a valid .json file.');
      return;
    }

    this.uploadedFile.set(file);
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const json = JSON.parse(e.target?.result as string);
        const path = this.apiService.validateAndParsePath(json);
        this.parsedPath.set(path);
        if (path) {
          this.addLearningPathEvent.emit(path);
        }
      } catch {
        this.uploadError.set('Invalid JSON structure. Please check the file format.');
        this.uploadedFile.set(null);
      }
    };
    reader.readAsText(file);
  }

  clearUpload() {
    this.uploadedFile.set(null);
    this.parsedPath.set(null);
    this.uploadError.set(null);
  }

  // ── Generate handlers ───
  generatePath() {
    if (!this.canGenerate()) return;
    this.isGenerating.set(true);
    this.generationError.set(null);
    this.generatedPath.set(null);

    this.apiService
      .generateFromDescriptions(this.currentJobDescription(), this.targetJobDescription())
      .subscribe({
        next: (path) => {
          this.generatedPath.set(getPathFromLLMResponse(path));
          this.isGenerating.set(false);
        },
        error: (err) => {
          this.generationError.set(
            err instanceof Error ? err.message : 'Generation failed. Please try again.',
          );
          this.isGenerating.set(false);
        },
      });
  }

  // ── Select handlers ───────────────────────────────────────────────────────
  selectSource(profile: OccupationalProfile) {
    if (this.selectedSource()?.id === profile.id) {
      this.selectedSource.set(null);
    } else {
      this.selectedSource.set(profile);
    }
    this.selectedPath.set(null);
  }

  selectTarget(profile: OccupationalProfile) {
    if (this.selectedTarget()?.id === profile.id) {
      this.selectedTarget.set(null);
    } else {
      this.selectedTarget.set(profile);
    }
    this.selectedPath.set(null);
  }

  generateFromSelected() {
    const src = this.selectedSource();
    const tgt = this.selectedTarget();
    if (!src || !tgt) return;

    this.isLoadingSelected.set(true);
    this.selectedPath.set(null);

    this.apiService.generateFromProfiles([src], tgt).subscribe({
      next: (response) => {
        this.selectedPath.set(getPathFromLLMResponse(response));
        this.isLoadingSelected.set(false);
      },
      error: (err) => {
        this.selectedPath.set(null);
        this.isLoadingSelected.set(false);
      },
    });
  }

  downloadPath(path: LearningPath) {
    const blob = new Blob([JSON.stringify(path, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `learning-path-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }
}
