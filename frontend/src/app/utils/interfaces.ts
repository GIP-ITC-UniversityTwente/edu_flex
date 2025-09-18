export interface LearningPath {
  type: string;
  title: string;
  abstract: string;
};

export interface Course {
  type: string;
  title: string;
  course_title?: string;
  abstract: string;
  deliveryModes?: string[];
  softwareUsed?: string[];
  programme?: string;
  specialisations?: string;
  prerequisite?: string;
  numberOfECs?: number;
  startDate?: Date;
  endDate?: Date;
  durationInWeeks?: number;
  topics?: string[];
  link?: string;
};

export interface OccupationalProfile {
  type: string;
  title: string;
  abstract: string;
};

export interface Content {
  type: string;
  title: string,
  abstract: string;
  graph?: any;
  selectedElement?: any;
}
