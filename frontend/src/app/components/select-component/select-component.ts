import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  HostListener,
  computed,
  effect,
  forwardRef,
  input,
  output,
  signal,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { NG_VALUE_ACCESSOR, ControlValueAccessor } from '@angular/forms';

export interface SelectOption<T = unknown> {
  label: string;
  value: T;
  disabled?: boolean;
  /** Optional secondary text shown under the label (e.g. an email, a code) */
  description?: string;
}

@Component({
  selector: 'app-select-component',
  imports: [CommonModule, FormsModule],
  templateUrl: './select-component.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => SearchableSelectComponent),
      multi: true,
    },
  ],
  host: {
    class: 'block relative w-full text-sm text-gray-900',
    '[class.opacity-50]': 'disabled()',
    '[class.pointer-events-none]': 'disabled()',
  },
})
export class SearchableSelectComponent<T = unknown> implements ControlValueAccessor {
  // ---- Public API -----------------------------------------------------

  /** The full list of options to choose from. */
  options = input<SelectOption<T>[]>([]);

  /** Turn on to allow selecting more than one option. */
  multiple = input<boolean>(false);

  /** Text shown when nothing is selected. */
  placeholder = input<string>('Select an option');

  /** Text shown in the filter textbox. */
  searchPlaceholder = input<string>('Search...');

  /** Set to false to hide the filter textbox (e.g. for short lists). */
  searchable = input<boolean>(true);

  /** Shows a small "x" to clear the current selection. */
  clearable = input<boolean>(true);

  /** Text shown when the filter matches nothing. */
  emptyText = input<string>('No results found');

  /** Max height (px) of the dropdown panel before it scrolls. */
  panelMaxHeight = input<number>(280);

  /** When true, typing a value that isn't in the list offers a "create" row. */
  allowCreate = input<boolean>(false);

  /** Template for the create row's label. `{term}` is replaced with the typed text. */
  createLabelTemplate = input<string>('Add "{term}"');

  /**
   * Builds the SelectOption for a newly created value. Override this if your
   * values aren't plain strings (e.g. to create `{ id, label }` objects).
   */
  createOptionFactory = input<(term: string) => SelectOption<T>>((term: string) => ({
    label: term,
    value: term as unknown as T,
  }));

  /** Emits whenever the user creates a new option. */
  optionCreated = output<SelectOption<T>>();

  // ---- Internal state ---------------------------------------------------

  protected isOpen = signal(false);
  protected searchTerm = signal('');
  protected highlightedIndex = signal(0);
  protected disabled = signal(false);

  /** Selected values, always stored as an array internally (single = array of 1 or 0). */
  protected selected = signal<T[]>([]);

  /** Options created at runtime via the "Add ..." row, kept alongside the input options. */
  protected createdOptions = signal<SelectOption<T>[]>([]);

  /** The full option list: whatever was passed in, plus anything created so far. */
  protected allOptions = computed(() => [...this.options(), ...this.createdOptions()]);

  protected filteredOptions = computed(() => {
    const term = this.searchTerm().trim().toLowerCase();
    const opts = this.allOptions();
    if (!term) return opts;
    return opts.filter(
      (o) =>
        o.label.toLowerCase().includes(term) || (o.description ?? '').toLowerCase().includes(term),
    );
  });

  /** True when the typed term doesn't exactly match any existing option's label. */
  protected exactMatchExists = computed(() => {
    const term = this.searchTerm().trim().toLowerCase();
    if (!term) return true;
    return this.allOptions().some((o) => o.label.toLowerCase() === term);
  });

  /** Whether to show the "Add ..." row at the bottom of the list. */
  protected showCreateOption = computed(
    () => this.allowCreate() && this.searchTerm().trim().length > 0 && !this.exactMatchExists(),
  );

  protected createLabelText = computed(() =>
    this.createLabelTemplate().replace('{term}', this.searchTerm().trim()),
  );

  protected hasSelection = computed(() => this.selected().length > 0);

  /** Human-readable summary shown on the trigger when the select is closed. */
  protected triggerLabel = computed(() => {
    const sel = this.selected();
    if (sel.length === 0) return this.placeholder();
    if (!this.multiple()) {
      return this.labelFor(sel[0]) ?? this.placeholder();
    }
    if (sel.length === 1) return this.labelFor(sel[0]) ?? '1 selected';
    return `${sel.length} selected`;
  });

  private onChange: (value: T | T[] | null) => void = () => {};
  private onTouched: () => void = () => {};

  constructor(private elementRef: ElementRef<HTMLElement>) {
    // Keep the highlighted row in range whenever the filtered list (or the
    // create row's visibility) changes.
    effect(() => {
      const len = this.filteredOptions().length + (this.showCreateOption() ? 1 : 0);
      if (this.highlightedIndex() >= len) {
        this.highlightedIndex.set(Math.max(0, len - 1));
      }
    });
  }

  // ---- ControlValueAccessor ---------------------------------------------

  writeValue(value: T | T[] | null): void {
    if (value === null || value === undefined) {
      this.selected.set([]);
    } else if (Array.isArray(value)) {
      this.selected.set(value);
    } else {
      this.selected.set([value]);
    }
  }

  registerOnChange(fn: (value: T | T[] | null) => void): void {
    this.onChange = fn;
  }

  registerOnTouched(fn: () => void): void {
    this.onTouched = fn;
  }

  setDisabledState(isDisabled: boolean): void {
    this.disabled.set(isDisabled);
  }

  // ---- User interaction ---------------------------------------------------

  protected toggleOpen(): void {
    if (this.disabled()) return;
    this.isOpen.update((v) => !v);
    if (this.isOpen()) {
      this.searchTerm.set('');
      this.highlightedIndex.set(this.indexOfFirstSelectedOrZero());
      queueMicrotask(() => this.focusSearchInput());
    } else {
      this.onTouched();
    }
  }

  protected close(): void {
    if (!this.isOpen()) return;
    this.isOpen.set(false);
    this.onTouched();
  }

  protected selectOption(option: SelectOption<T>): void {
    if (option.disabled) return;

    if (this.multiple()) {
      const current = this.selected();
      const exists = current.some((v) => this.equals(v, option.value));
      const next = exists
        ? current.filter((v) => !this.equals(v, option.value))
        : [...current, option.value];
      this.selected.set(next);
      this.onChange(next);
    } else {
      this.selected.set([option.value]);
      this.onChange(option.value);
      this.close();
    }
  }

  protected isSelected(option: SelectOption<T>): boolean {
    return this.selected().some((v) => this.equals(v, option.value));
  }

  protected removeChip(value: T, event: MouseEvent): void {
    event.stopPropagation();
    const next = this.selected().filter((v) => !this.equals(v, value));
    this.selected.set(next);
    this.onChange(next);
  }

  protected clearAll(event: MouseEvent): void {
    event.stopPropagation();
    this.selected.set([]);
    this.onChange(this.multiple() ? [] : null);
  }

  protected labelFor(value: T): string | undefined {
    return this.allOptions().find((o) => this.equals(o.value, value))?.label;
  }

  /** Tailwind classes for the trigger button, based on open state. */
  protected triggerClasses() {
    return this.isOpen()
      ? 'border-blue-500 ring-2 ring-blue-500/20'
      : 'border-gray-300 hover:border-gray-400';
  }

  /** Tailwind classes for a single option row. */
  protected optionRowClasses(option: SelectOption<T>, index: number) {
    return {
      'bg-blue-50': index === this.highlightedIndex(),
      'font-medium text-blue-600': !this.multiple() && this.isSelected(option),
      'opacity-40 cursor-not-allowed': !!option.disabled,
    };
  }

  /** Builds a new option from the current search term, adds it to the list, and selects it. */
  protected createAndSelectOption(): void {
    const term = this.searchTerm().trim();
    if (!term) return;

    const newOption = this.createOptionFactory()(term);
    this.createdOptions.update((list) => [...list, newOption]);
    this.optionCreated.emit(newOption);
    this.selectOption(newOption);
    this.searchTerm.set('');
  }

  // ---- Keyboard navigation ---------------------------------------------

  protected onSearchKeydown(event: KeyboardEvent): void {
    const list = this.filteredOptions();
    const totalRows = list.length + (this.showCreateOption() ? 1 : 0);

    switch (event.key) {
      case 'ArrowDown':
        event.preventDefault();
        this.highlightedIndex.update((i) => Math.min(i + 1, totalRows - 1));
        this.scrollHighlightedIntoView();
        break;
      case 'ArrowUp':
        event.preventDefault();
        this.highlightedIndex.update((i) => Math.max(i - 1, 0));
        this.scrollHighlightedIntoView();
        break;
      case 'Enter': {
        event.preventDefault();
        const idx = this.highlightedIndex();
        if (idx < list.length) {
          const opt = list[idx];
          if (opt) this.selectOption(opt);
        } else if (this.showCreateOption()) {
          this.createAndSelectOption();
        }
        break;
      }
      case 'Escape':
        event.preventDefault();
        this.close();
        break;
      case 'Tab':
        this.close();
        break;
    }
  }

  @HostListener('document:click', ['$event'])
  protected onDocumentClick(event: MouseEvent): void {
    if (!this.elementRef.nativeElement.contains(event.target as Node)) {
      this.close();
    }
  }

  // ---- Helpers ---------------------------------------------------------

  private equals(a: T, b: T): boolean {
    return a === b;
  }

  private indexOfFirstSelectedOrZero(): number {
    const list = this.filteredOptions();
    const sel = this.selected();
    if (sel.length === 0) return 0;
    const idx = list.findIndex((o) => this.equals(o.value, sel[0]));
    return idx >= 0 ? idx : 0;
  }

  private focusSearchInput(): void {
    this.elementRef.nativeElement.querySelector<HTMLInputElement>('[data-select-search]')?.focus();
  }

  private scrollHighlightedIntoView(): void {
    queueMicrotask(() => {
      this.elementRef.nativeElement
        .querySelector('[data-highlighted="true"]')
        ?.scrollIntoView({ block: 'nearest' });
    });
  }

  protected trackByValue = (_: number, option: SelectOption<T>) =>
    option.value as unknown as string | number;
}
