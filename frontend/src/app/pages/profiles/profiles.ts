import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

import { ApiService } from '../../services/api.service';
import { ToastService } from '../../components/toast/toast.service';
import { AuthService } from '../../services/auth.service';
import { ConfirmDialogService } from '../../components/confirm-dialog/confirm-dialog.service';
import { OccupationalProfile } from '../../utils/interfaces';
import { ProfileUploadRequest } from '../../models';
import { apiErrorMessage } from '../../utils/utils';
import { ProfileFormDrawerComponent } from './profile-form-drawer.component';

@Component({
  selector: 'app-profiles',
  imports: [CommonModule, FormsModule, RouterModule, ProfileFormDrawerComponent],
  templateUrl: './profiles.html',
  styleUrl: './profiles.scss',
})
export class ProfilesPage implements OnInit {
  readonly apiService = inject(ApiService);
  readonly toast = inject(ToastService);
  private authService = inject(AuthService);
  private confirmDialog = inject(ConfirmDialogService);
  currentUser$ = this.authService.currentUser$;

  profiles = signal<OccupationalProfile[]>([]);

  protected readonly searchTerm = signal('');
  protected readonly pageSize = signal(6);
  protected readonly currentPage = signal(1);
  protected readonly isDrawerOpen = signal(false);
  protected readonly editingProfile = signal<OccupationalProfile | null>(null);

  ngOnInit(): void {
    this.loadProfiles();
  }

  protected readonly filteredProfiles = computed(() => {
    const term = this.searchTerm().trim().toLowerCase();

    return this.profiles().filter((profile) => {
      if (!term) {
        return true;
      }

      const haystack = [profile.title, profile.description ?? '', ...(profile.skills ?? [])]
        .join(' ')
        .toLowerCase();

      return haystack.includes(term);
    });
  });

  protected readonly totalPages = computed(() =>
    Math.max(1, Math.ceil(this.filteredProfiles().length / this.pageSize())),
  );

  protected readonly pagedProfiles = computed(() => {
    const page = this.currentPage();
    const size = this.pageSize();
    const start = (page - 1) * size;
    return this.filteredProfiles().slice(start, start + size);
  });

  protected readonly pageNumbers = computed(() => {
    const total = this.totalPages();
    const current = this.currentPage();
    const windowSize = Math.min(5, total);

    let start = Math.max(1, current - Math.floor(windowSize / 2));
    const end = Math.min(total, start + windowSize - 1);
    start = Math.max(1, end - windowSize + 1);

    return Array.from({ length: end - start + 1 }, (_, i) => start + i);
  });

  protected readonly resultCountLabel = computed(() => {
    const count = this.filteredProfiles().length;
    return count === 1 ? '1 profile' : `${count} profiles`;
  });

  protected onSearchChange(value: string): void {
    this.searchTerm.set(value);
    this.currentPage.set(1);
  }

  protected goToPage(page: number): void {
    this.currentPage.set(Math.min(Math.max(page, 1), this.totalPages()));
  }

  protected nextPage(): void {
    this.goToPage(this.currentPage() + 1);
  }

  protected previousPage(): void {
    this.goToPage(this.currentPage() - 1);
  }

  protected openAddDrawer(): void {
    this.editingProfile.set(null);
    this.isDrawerOpen.set(true);
  }

  protected openEditDrawer(profile: OccupationalProfile): void {
    this.editingProfile.set(profile);
    this.isDrawerOpen.set(true);
  }

  protected closeDrawer(): void {
    this.isDrawerOpen.set(false);
    this.editingProfile.set(null);
  }

  protected trackByProfileId(index: number, profile: OccupationalProfile): string {
    return profile.id ?? `${profile.title}-${index}`;
  }

  protected delete(profile: OccupationalProfile): void {
    this.confirmDialog
      .confirm({
        title: 'Delete Occupational Profile',
        message: `Delete this profile, '${profile.title}'?`,
        variant: 'warning',
        confirmLabel: 'Yes',
        cancelLabel: 'No',
      })
      .then((confirmed) => {
        if (confirmed) {
          this.apiService.deleteProfile(profile.id!).subscribe({
            next: () => {
              this.toast.success('Occupational profile deleted.');
              this.loadProfiles();
            },
            error: (error) => {
              this.toast.error(apiErrorMessage(error, 'Failed to delete profile.'));
            },
          });
        }
      });
  }

  protected onProfileUploaded(request: ProfileUploadRequest) {
    this.apiService.uploadProfile(request).subscribe({
      next: (res) => {
        this.toast.success(`Successfully uploaded ${res.processed_count} profile(s).`);
        if (res.warnings && res.warnings.length > 0) {
          console.log(res.warnings);
        }
        this.loadProfiles();
        this.searchTerm.set('');
        this.currentPage.set(1);
      },
      error: (err) => {
        this.toast.error(apiErrorMessage(err, 'An error occurred during upload.'));
      },
    });
  }

  protected onProfileSaved(profile: OccupationalProfile): void {
    const newProfile: OccupationalProfile = {
      description: profile.description!,
      title: profile.title,
      skills: profile.skills ?? [],
      is_public: profile.is_public ?? false,
    };
    if (this.editingProfile()) {
      this.apiService.updateProfile(profile.id!, newProfile).subscribe({
        next: (addedProfile) => {
          this.loadProfiles();
          this.toast.success('Occupational profile updated successfully.');
          console.log('Edited profile: ', addedProfile);
        },
        error: (error: any) => {
          this.toast.error(apiErrorMessage(error, 'There was an error when updating the profile.'));
          console.log(error);
        },
      });
    } else {
      this.apiService.addProfile(newProfile).subscribe({
        next: (addedProfile) => {
          this.loadProfiles();
          this.searchTerm.set('');
          this.currentPage.set(1);
          this.toast.success('Occupational profile added successfully.');
        },
        error: (error) => {
          this.toast.error(apiErrorMessage(error, 'There was an error when adding the new profile.'));
          console.log(error);
        },
      });
    }
    this.isDrawerOpen.set(false);
    this.editingProfile.set(null);
  }

  protected profileCode(profile: OccupationalProfile, index: number): string {
    const letters = (profile.title.match(/[A-Za-z]/g) ?? ['C']).slice(0, 3).join('').toUpperCase();
    const num = 100 + index * 4;
    return `${letters}-${num}`;
  }

  loadProfiles() {
    this.apiService.getOccupationalProfiles().subscribe({
      next: (fetchedProfiles) => {
        this.profiles.set(fetchedProfiles);
      },
      error: (response) => {
        this.toast.error(apiErrorMessage(response, 'Failed to load occupational profiles.'));
        this.profiles.set([]);
      },
    });
  }
}
