import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { ApiService } from '../../../services/api.service';
import { OccupationalProfile } from '../../../utils/interfaces';

@Component({
  selector: 'app-profile-detail',
  imports: [CommonModule, RouterLink],
  templateUrl: './profile-detail.html',
  styleUrl: './profile-detail.scss',
})
export class ProfileDetailPage {
  readonly route = inject(ActivatedRoute);
  readonly apiService = inject(ApiService);

  profile = signal<OccupationalProfile | null>(null);

  ngOnInit(): void {
    const profileId = this.route.snapshot?.paramMap.get('id');

    if (profileId) {
      this.loadProfile(profileId);
    }
  }

  loadProfile(profileId: string): void {
    this.apiService.getOccupationalProfile(profileId).subscribe({
      next: (fetchedProfile) => {
        this.profile.set(fetchedProfile);
      },
      error: (response) => {
        this.profile.set(null);
        console.log(response);
      },
    });
  }
}
