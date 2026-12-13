export type CreationMode = 'upload' | 'generate' | 'select';
export interface OccupationalProfile {
  id?: string;
  title: string;
  description?: string;
  category?: string;
  skills?: string[];
  icon?: string;
  is_public?: boolean;
  author_id?: string;
}

export interface Content {
  type: string;
  title: string;
  abstract: string;
  graph?: any;
  selectedElement?: any;
}
