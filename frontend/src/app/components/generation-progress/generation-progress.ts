import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { GENERATION_STAGES, GenerationProgressService } from '../../services/generation-progress.service';

/**
 * Which stage of the path generation is running (D40): "Step 2 of 4:
 * Finding matching courses…" with a bar per stage. Takes its colour from
 * the surrounding text, so it fits the light home page and the dark drawer.
 */
@Component({
  selector: 'app-generation-progress',
  templateUrl: './generation-progress.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { class: 'inline-flex flex-col gap-1.5', role: 'status', 'aria-live': 'polite' },
})
export class GenerationProgressComponent {
  private readonly progress = inject(GenerationProgressService);

  readonly stages = GENERATION_STAGES;
  /** Index of the running stage; -1 before the first one is reported. */
  readonly current = computed(() => GENERATION_STAGES.findIndex((s) => s.stage === this.progress.stage()));
}
