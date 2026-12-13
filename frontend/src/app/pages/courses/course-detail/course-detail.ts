import { Component, inject, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import * as uuid from 'uuid';
import { CourseDetailPanelComponent } from 'spacesuite-learning-path-vis-lib';
import { ActivatedRoute, RouterLink } from '@angular/router';

import { Course } from '../../../models';

import { ApiService } from '../../../services/api.service';

@Component({
  selector: 'app-course-detail',
  imports: [CommonModule, CourseDetailPanelComponent, RouterLink],
  templateUrl: './course-detail.html',
  styleUrl: './course-detail.scss',
})
export class CourseDetailPage implements OnInit {
  readonly route = inject(ActivatedRoute);
  readonly apiService = inject(ApiService);

  course = signal<Course | null>(null);

  ngOnInit(): void {
    const courseId = this.route.snapshot?.paramMap.get('id');

    if (courseId) {
      this.loadCourse(courseId);
    }
  }

  loadCourse(courseId: string): void {
    // Fetch courses from the apiService and initialize the courses
    this.apiService.getCourse(courseId).subscribe({
      next: (course) => {
        let duration = null;
        const credits = course.credits;
        if (credits) {
          const stringMatches = credits.match(/\d+/g) || [];
          const numbers = stringMatches.map(Number);
          if (numbers.length > 0) {
            duration = `${numbers.slice(0, 2).join('.') * 28} hours`;
          }
        }
        this.course.set({
          id: course.id ?? uuid.v4(),
          label: course.title,
          uri: course.url,
          description: course.content,
          difficulty: course.difficulty ?? 'unknown',
          duration: duration ?? '',
          skills: course.skills_gained ?? [],
          prerequisite_skills: course.prerequisite_skills ?? [],
          author_id: course.author_id,
          learning_objectives: course.learning_outcomes,
          organization: course.organization,
        });
      },
      error: (response) => {
        this.course.set(null);
        console.log(response);
      },
    });
  }
}
