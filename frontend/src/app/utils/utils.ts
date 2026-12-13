import { Concept, Course, LearningPath } from 'spacesuite-learning-path-vis-lib';
import { PlotResponse } from '../models';
import * as uuid from 'uuid';

export const getConceptByName = (concepts: Concept[], name: string): Concept | null => {
  return concepts.find((c) => c.label === name) ?? null;
};

export const getPathFromLLMResponse = (response: PlotResponse): LearningPath => {
  const concepts: Concept[] = response.skills_covered.map((c) => {
    return { id: uuid.v4(), label: c, description: c };
  });
  const courses: Course[] = [];

  response.trajectory.forEach((course) => {
    const conceptIds: string[] = [];
    course.covered_skills.forEach((c) => {
      const concept = getConceptByName(concepts, c);
      if (concept !== null && concept.id) {
        conceptIds.push(concept.id);
      }
    });
    courses.push({
      id: uuid.v4(),
      label: course.title,
      description: course.description,
      duration: `${course.duration} hours`,
      difficulty: 'unknown',
      uri: course.url,
      conceptIds: conceptIds,
      skills: course.skills_gained,
    } as Course);
  });

  const id = uuid.v4();
  const learningPath: LearningPath = {
    id: id,
    label: response.title,
    description: response.description,
    uri: `/learning-paths/${id}`,
    courses: courses,
    concepts: concepts,
  };
  return learningPath;
};

export const getTotalDuration = (learningPath: LearningPath): string | undefined => {
  let totalHours = 0;
  learningPath.courses.forEach((course) => {
    // Assuming duration is in the format "X weeks" or "Y days" or "Z hours" or "N months"
    const duration = course.duration || '';
    const match = duration.match(/(\d+)\s*(week|day|hour|month)s?/i);
    if (match) {
      const value = parseInt(match[1], 10);
      const unit = match[2].toLowerCase();
      switch (unit) {
        case 'hour':
          totalHours += value;
          break;
        case 'day':
          totalHours += value * 8; // Assuming 1 day = 8 hours
          break;
        case 'week':
          totalHours += value * 40; // Assuming 1 week = 40 hours
          break;
        case 'month':
          totalHours += value * 160; // Assuming 1 month = 160 hours
          break;
      }
    }
  });
  if (totalHours === 0) {
    return undefined;
  }
  // If totalHours is less than 1, return in minutes
  if (totalHours < 1) {
    const totalMinutes = Math.round(totalHours * 60);
    return `${totalMinutes} minutes`;
  }
  // If totalHours is more than 40, return in weeks
  if (totalHours >= 40) {
    const totalWeeks = Math.round(totalHours / 40);
    return `${totalWeeks} week${totalWeeks > 1 ? 's' : ''}`;
  }
  // If totalHours is more than 160, return in months
  if (totalHours >= 160) {
    const totalMonths = Math.round(totalHours / 160);
    return `${totalMonths} month${totalMonths > 1 ? 's' : ''}`;
  }
  // Otherwise, return in hours
  return `${totalHours} hours`;
};
