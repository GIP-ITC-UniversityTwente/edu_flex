import {
  Component,
  signal,
  input,
  output,
  ChangeDetectionStrategy,
  HostListener,
} from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-right-drawer-component',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './right-drawer-component.html',
  styleUrls: ['./right-drawer-component.scss'],
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class RightDrawerComponent {
  title = input<string>('Learning Path Creator');
  description = input<string>('Generate your career roadmap');

  /** Controlled open state passed from the parent */
  isOpen = input<boolean>(false);

  /** Width of the drawer — Tailwind max-w class or a px value */
  width = input<string>('600px');

  /** Emitted when the drawer requests to be closed */
  closed = output<void>();

  close() {
    this.closed.emit();
  }

  @HostListener('document:keydown.escape')
  onEscape() {
    if (this.isOpen()) this.close();
  }
}
