/** An example for the free-text form: what the learner has, and what they aim for. */
export interface DescriptionExample {
  label: string;
  current: string;
  target: string;
}

/**
 * Checked against the local catalogue on 2026-12-13 through POST /generate:
 * each gives status ok and a path (2, 6 and 5 courses) with no target skill
 * missing. Check again when the catalogue or the pipeline changes.
 */
export const DESCRIPTION_EXAMPLES: DescriptionExample[] = [
  {
    label: 'Hydrologist to flood mapping',
    current: "I'm a hydrologist. I know Python, statistics and basic GIS, and I model river discharge.",
    target: 'I want to map floods with satellite radar (SAR) and remote sensing, and analyse the results in a GIS.',
  },
  {
    label: 'Urban planner to spatial analysis',
    current: "I'm an urban planner. I work with paper maps, spreadsheets and zoning plans.",
    target: 'I want to analyse spatial data with GIS and Python, and plan cities from land-use and population data.',
  },
  {
    label: 'Developer to satellite imagery',
    current: "I'm a software developer. I program in Python and have built web applications and databases.",
    target: 'I want to process satellite images with remote sensing and machine learning, for example to classify land cover.',
  },
];
