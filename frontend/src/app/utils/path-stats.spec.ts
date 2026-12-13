import { EduflexLearningPath } from '../models';
import { pathStats, targetSkills } from './path-stats';

const path = (overrides: Partial<EduflexLearningPath> = {}) =>
  ({
    label: 'P', description: 'd',
    concepts: [{ id: 'c1', label: 'GIS' }],
    skills_missing: ['Radar'],
    target_skills: ['GIS (QGIS)', 'Radar', 'Python'],
    courses: [
      { label: 'Intro to GIS', credits: '5 EC', duration: '140 hours' },
      { label: 'Field work', credits: '2,5 EC', duration: undefined },
      { label: 'Reading club', credits: '' },
    ],
    ...overrides,
  }) as unknown as EduflexLearningPath;

describe('path stats (D41)', () => {
  it('sorts target skills into had, taught and not covered', () => {
    expect(targetSkills(path())).toEqual([
      { label: 'GIS (QGIS)', state: 'covered' },
      { label: 'Radar', state: 'missing' },
      { label: 'Python', state: 'have' },
    ]);
  });

  it('uses the covered and missing skills on older paths', () => {
    expect(targetSkills(path({ target_skills: undefined })).map((t) => t.state)).toEqual(['covered', 'missing']);
    expect(targetSkills(null)).toEqual([]);
  });

  it('totals credits and hours and counts the unknown ones', () => {
    const stats = pathStats(path());
    expect(stats.courses).toEqual(['Intro to GIS', 'Field work', 'Reading club']);
    expect([stats.met, stats.percentMet]).toEqual([2, 67]);
    expect([stats.credits, stats.creditsUnlisted]).toEqual([7.5, 1]);
    expect([stats.hours, stats.hoursUnknown]).toEqual([140, 2]);
  });

  it('gives null totals when nothing is known', () => {
    const stats = pathStats(path({ courses: [{ label: 'A', credits: '' }] as never, target_skills: [] }));
    expect([stats.credits, stats.hours, stats.percentMet]).toEqual([null, null, 0]);
  });
});
