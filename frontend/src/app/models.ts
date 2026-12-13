import { LearningPath, Course as LPCourse } from 'spacesuite-learning-path-vis-lib';

export type GenerationState = 'idle' | 'generating' | 'success' | 'error';
export type Difficulty = 'steady' | 'moderate' | 'strenuous';
/**
 * Mirrors the JSON contract returned by the learning path agent.
 * source_profile / target_profile / route come straight off the API;
 * the view-model fields (difficulty label, sparkline) are derived in the component.
 */
export interface Waypoint {
  order: number;
  skill: string;
  resourceType?: string;
  estimatedHours?: number;
}

export interface CareerRoute {
  id: string;
  sourceTitle: string;
  targetTitle: string;
  difficulty: Difficulty;
  durationHours: number;
  milestoneCount: number;
  hoursPerWeek: number;
  sparkline: number[];
  learningPath?: LearningPath;

  author_id?: string;
  created_at?: Date;
  is_public?: boolean;

  current_skills?: string[];
  skills_covered?: string[];
  target_skills?: string[];
}

export interface PlotRequest {
  sourceProfile: string;
  targetProfile: string;
}

export interface CourseTrajectory {
  title: string;
  description: string;
  aim: string;
  skills_gained: string[];
  covered_skills: string[];
  credits: string[];
  duration: number;
  url: string;
}

export interface PlotResponse {
  title: string;
  description: string;
  current_skills: string[];
  skills_covered: string[];
  skills_missing: string[];
  target_skills: string[];
  trajectory: CourseTrajectory[];
}

export interface SkillSuggestionRequest {
  label: string;
  description?: string;
  difficulty?: string;
}

export interface SkillSuggestionResponse {
  skills: string[];
  prerequisite_skills: string[];
}

export interface ProfileSkillSuggestionRequest {
  label: string;
  description?: string;
}

export interface ProfileSkillSuggestionResponse {
  skills: string[];
}

export interface ProfileUploadRequest {
  file: File;
}

export interface ProfileSaveRequest {
  title: string;
  description: string;
  skills: string[];
  is_public: boolean;
}

export interface ProfileResponse {
  msg: string;
  processed_count: number;
  warnings: string[];
}

export interface CourseRequest {
  title: string;
  content: string;
  credits: string;
  skills_gained: string[];
  prerequisite_skills: string[];
  url: string;
  is_public: boolean;
  organization: string;
}

export interface CourseResponse {
  id: string;
  title: string;
  content: string;
  credits: string;
  skills_gained: string[];
  prerequisite_skills: string[];
  url: string;
  course_code?: string;
  internal_id?: string;
  aim?: string;
  author_id?: string;
  organization?: string;
  learning_outcomes?: any[];
}

export interface User {
  id: string;
  email: string;
  name: string;
  avatar_url?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface Course extends LPCourse {
  author_id?: string;
  duration?: string;
  is_public?: boolean;
}
