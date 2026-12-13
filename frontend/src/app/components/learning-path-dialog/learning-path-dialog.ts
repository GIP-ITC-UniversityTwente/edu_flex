import { Component, OnInit, inject } from '@angular/core';
import { FormControl, FormsModule, ReactiveFormsModule } from '@angular/forms';
import { Observable } from 'rxjs';
import { map, startWith } from 'rxjs/operators';
import { AsyncPipe } from '@angular/common';
import { MatAutocompleteModule } from '@angular/material/autocomplete';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { CommonModule } from '@angular/common';
import { MatButtonModule } from '@angular/material/button';

import {
  MAT_DIALOG_DATA,
  MatDialogTitle,
  MatDialogActions,
  MatDialogClose,
  MatDialogContent,
  MatDialogRef,
} from '@angular/material/dialog';

import { OccupationalProfile } from '../../utils/interfaces';

@Component({
  selector: 'app-header',
  imports: [
    FormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatAutocompleteModule,
    ReactiveFormsModule,
    AsyncPipe,
    CommonModule,
    MatDialogTitle,
    MatDialogContent,
    MatDialogActions,
    MatDialogClose,
    MatButtonModule,
  ],
  templateUrl: './learning-path-dialog.html',
  styleUrl: './learning-path-dialog.css',
})
export class LearningPathDialog implements OnInit {
  readonly dialogRef = inject(MatDialogRef<LearningPathDialog>);
  readonly data = inject(MAT_DIALOG_DATA);

  startProfileControl = new FormControl(this.data.startProfile ?? '');
  targetProfileControl = new FormControl(this.data.targetProfile ?? '');

  filteredStartProfileOptions!: Observable<OccupationalProfile[]>;
  filteredTargetProfileOptions!: Observable<OccupationalProfile[]>;

  occupationalProfiles: OccupationalProfile[] = this.data?.occupationalProfiles ?? [];

  ngOnInit() {
    this.filteredStartProfileOptions = this.startProfileControl.valueChanges.pipe(
      startWith(''),
      map((value) => this._filter(value)),
    );

    this.filteredTargetProfileOptions = this.targetProfileControl.valueChanges.pipe(
      startWith(''),
      map((value) => this._filter(value)),
    );
  }

  async selectStartProfile(profile: OccupationalProfile, i: number) {
    //
  }

  async selectEndProfile(profile: OccupationalProfile, i: number) {
    //
  }

  private _filter(profile: string): OccupationalProfile[] {
    let filterValue = profile.toLowerCase();

    return this.occupationalProfiles.filter((item) =>
      item.title.toLowerCase().includes(filterValue),
    );
  }

  onSearchClicked(): void {
    this.dialogRef.close({
      start: this.startProfileControl.value,
      target: this.targetProfileControl.value,
    });
  }
}
