import { Component, signal, OnInit, AfterViewInit, ChangeDetectionStrategy, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { CommonModule } from '@angular/common';
import { initFlowbite } from 'flowbite';
import {MatIconModule} from '@angular/material/icon';
import {MatButtonModule} from '@angular/material/button';
import { HttpClientModule } from '@angular/common/http';

import { MatDialog, MAT_DIALOG_DATA } from '@angular/material/dialog';

import { HeaderComponent } from './header-component/header-component';
import { FlowbiteService } from './services/flowbite.service';

import { Course, LearningPath, OccupationalProfile, Content } from './utils/interfaces';
import { ApiService } from './services/api.service';
import { LearningPathDialog } from './dialogs/learning-path-dialog';


@Component({
  selector: 'app-root',
  imports: [
    RouterOutlet,
    HttpClientModule,
    HeaderComponent,
    MatButtonModule,
    MatIconModule,
    CommonModule
  ],
  templateUrl: './app.html',
  styleUrls: ['./app.css'],
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [ApiService]
})
export class App implements OnInit, AfterViewInit {
  protected readonly title = signal('EduFlex Application');

  learningPathSearchItem: string = '';
  learningPaths = LEARNING_PATH_DATA;

  courseSearchItem: string = '';
  courses: Course[] = [];

  occupationSearchItem: string = '';
  occupationalProfiles = OccupationalProfile_DATA;

  clearLearnigPathSearch = false;
  clearCourseSearch = false;
  clearProfileSearch = false;

  content = signal<Content>({
    type: 'Learning Path',
    title: 'Title',
    abstract: 'This is the description area.',
    graph: null
  });

  startProfille = signal('');
  targetProfile = signal('');

  dialog = inject(MatDialog);

  constructor(private flowbiteService: FlowbiteService, private apiService: ApiService,) { }

  ngOnInit(): void {
    this.flowbiteService.loadFlowbite((flowbite) => {
      initFlowbite();
    });

    this.loadCourses();
  }

  ngAfterViewInit() {

  }

  handleLearningPathChange(event: Event): void {
    const target = event.target as HTMLInputElement;

    this.learningPathSearchItem = target.value.toLowerCase();
    this.clearLearnigPathSearch = this.learningPathSearchItem.length > 0;

    const pathListElement = document.querySelector('#learning-path-list');
    const pathItems = pathListElement ? Array.from(pathListElement.children) : [];

    requestAnimationFrame(() => {
      pathItems.forEach((button, i) => {
        const shouldShow =
          button &&
          button.textContent &&
          button.textContent.toLowerCase().indexOf(this.learningPathSearchItem) > -1;
        (button as HTMLElement).style.display = shouldShow ? 'block' : 'none';
      });
    });
  }

  handleCourseChange(event: Event): void {
    const target = event.target as HTMLInputElement;

    this.courseSearchItem = target.value.toLowerCase();
    this.clearCourseSearch = this.courseSearchItem.length > 0;

    const courseListElement = document.querySelector('#course-list');
    const courseItems = courseListElement ? Array.from(courseListElement.children) : [];

    requestAnimationFrame(() => {
      courseItems.forEach((button, i) => {
        const shouldShow =
          button &&
          button.textContent &&
          button.textContent.toLowerCase().indexOf(this.courseSearchItem) > -1;
        (button as HTMLElement).style.display = shouldShow ? 'block' : 'none';
      });
    });
  }

  handleOccupationalProfileChange(event: Event): void {
    const target = event.target as HTMLInputElement;

    this.occupationSearchItem = target.value.toLowerCase();
    this.clearProfileSearch = this.occupationSearchItem.length > 0;

    const profileListElement = document.querySelector('#profile-list');
    const profileItems = profileListElement ? Array.from(profileListElement.children) : [];

    requestAnimationFrame(() => {
      profileItems.forEach((button, i) => {
        const shouldShow =
          button &&
          button.textContent &&
          button.textContent.toLowerCase().indexOf(this.occupationSearchItem) > -1;
        (button as HTMLElement).style.display = shouldShow ? 'block' : 'none';
      });
    });
  }

  clearLearningPath(): void {
    this.learningPathSearchItem = '';
    this.clearLearnigPathSearch = false;
  }

  clearCourse(): void {
    this.courseSearchItem = '';
    this.clearCourseSearch = false;
  }

  clearProfile(): void {
    this.occupationSearchItem = '';
    this.clearProfileSearch = false;
  }

  loadCourses(): void {
    // Fetch courses from the apiService and initialize the courses
    this.apiService.getCourses().subscribe({
      next: (fetchedCourses) => {
        this.courses = fetchedCourses.map((course: any) => ({
          ...course,
          title: course.course_title ?? course.title
        }));
      },
      error: (error) => {
        console.error('Failed to load courses:', error);
        this.courses = [];
      }
    });
  }

  async openLearningPathDialog() {
    const dialogRef = this.dialog.open(LearningPathDialog, {
      width: '600px',
      data: { occupationalProfiles: this.occupationalProfiles, startProfile: this.startProfille(), targetProfile: this.targetProfile() }
    });
    dialogRef.afterClosed().subscribe(result => {
      if (result !== undefined) {
        this.content.set({
          title: `Learning Path from ${result.start} to ${result.target}`,
          type: 'Learning Path',
          abstract: `This learning path is designed to guide learners from the skills and knowledge associated with the occupational profile of ${result.start} to those required for ${result.target}. It includes a curated selection of courses and resources that will help bridge the gap between these two profiles.`,
          graph: null
        });

        this.startProfille.set(result.start);
        this.targetProfile.set(result.target);
      }
    }
    );
  }

  async setContent(item: LearningPath | Course | OccupationalProfile, i: number) {
    this.content.set({
      type: item.type,
      title: item.title,
      abstract: item.abstract
    });
    if (item.type === 'Learning Path') {
      // handle LearningPath
    } else if (item.type === 'Course') {
      // handle Course
    } else if (item.type === 'Occupational Profile') {
      // handle OccupationalProfile
    }
  }
}


const LEARNING_PATH_DATA: LearningPath[] = [
  {
    type: 'Learning Path',
    title: 'Geo Health',
    abstract: "Geo Health",
  },
  {
    type: 'Learning Path',
    title: 'Geo Computation',
    abstract: "Geo Computation",
  },
];

const COURSES_DATA: Course[] = [
  {
    type: 'Course',
    title: 'Environmental modelling: causes and impacts of changing resources',
    abstract: "The previous Natural Resource Management (NRM) courses have focused on the inventory natural resources and to detect and assess changes in the environment such as loss of ecosystems and biodiversity, deforestation and forest degradation and threats to food security due to decreased crop yields. Different methods and techniques are available to guide NRM in its efforts to reverse resource degradation or alleviate its consequences. Proper understanding of cause and effect of changes in natural resources is crucial to achieve this. As these changes occur in the real-world, and not in a laboratory set-up, making statements about causal relations is a challenge.\n\nIn this course, students will study generic techniques and apply and evaluate environmental models that aim to estimate change in natural resources in response to environmental changes",
    deliveryModes: ['Online'],
    softwareUsed: ['ArcGIS'],
    programme: 'Geography',
    specialisations: 'Health',
    prerequisite: 'None',
    numberOfECs: 5,
    startDate: new Date('2024-09-01'),
    endDate: new Date('2024-12-01'),
    durationInWeeks: 12,
    topics: ['GIS', 'Health Mapping'],
    link: 'https://example.com/geo-health'
  },
  {
    type: 'Course',
    title: 'Hydrological and Environmental Cycles',
    abstract: "The interrelated Water and Energy cycle ultimate control all water presence and climatic processes on Earth, and consequently, the life of all beings and its quality. To understand those cycles is foundational to any conservative and sustainable action we, as professionals, may attempt in our environment. This course digs into the most critical and delicate balance of nature. \n\nTo explain the importance of the components of the water and energy cycle, the course envisages two end practical examples: the calculation of Water Productivity (Crop per Drop) and the evaluation of droughts. Water Productivity estimates is obtained after the studies of the radiation balance and evapotranspiration and droughts is the end product of the previous learnings and the addition of the precipitation, soil moisture and groundwater concepts. Along the course physical processes and their Remote Sensing retrievals are fully integrated.\n\nIt is to note that this Q2.1 is designed being supplementary to the Q2.2, in a dual treatment manner, wherein Q2.1 focuses on the understanding of Physical Processes and Q2.2 on Earth Observation of the Water and Energy Cycles of Earth System",
    deliveryModes: ['Onsite'],
    softwareUsed: ['QGIS'],
    programme: 'Geography',
    specialisations: 'Computation',
    prerequisite: 'Basic GIS',
    numberOfECs: 5,
    startDate: new Date('2024-09-01'),
    endDate: new Date('2024-12-01'),
    durationInWeeks: 12,
    topics: ['Spatial Analysis', 'Programming'],
    link: 'https://example.com/geo-computation'
  },
];


const OccupationalProfile_DATA: OccupationalProfile[] = [
  {
    type: 'Occupational Profile',
    title: 'Precision 3 agriculture technician 1',
    abstract: "Precision 3 agriculture technician 1",
  },
  {
    type: 'Occupational Profile',
    title: 'Earth observation expert',
    abstract: "Earth observation expert",
  },
];
