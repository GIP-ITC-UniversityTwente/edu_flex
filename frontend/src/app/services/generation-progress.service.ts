import { Injectable, signal } from '@angular/core';

/** The stages /generate/stream reports, in order (D40). */
export const GENERATION_STAGES = [
  { stage: 'reading', label: 'Reading your description' },
  { stage: 'searching', label: 'Finding matching courses' },
  { stage: 'checking', label: 'Checking the catalogue covers your goal' },
  { stage: 'building', label: 'Building your path' },
] as const;

export type GenerationStage = (typeof GENERATION_STAGES)[number]['stage'];

/**
 * The stage of the path generation that is running now, or null (D40).
 * ApiService sets it from /generate/stream; the home page and the drawer
 * form show it.
 */
@Injectable({ providedIn: 'root' })
export class GenerationProgressService {
  readonly stage = signal<GenerationStage | null>(null);
}
