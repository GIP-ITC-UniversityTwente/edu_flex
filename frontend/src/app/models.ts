import { CourseDifficulty, LearningPath, Course as LPCourse } from 'spacesuite-learning-path-vis-lib';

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
  learningPath?: EduflexLearningPath;

  author_id?: string;
  created_at?: Date;
  is_public?: boolean;

  current_skills?: string[];
  skills_covered?: string[];
  target_skills?: string[];
  /** Titles of the courses the owner finished (D38). The backend sends it only to the path's owner. */
  completed_courses?: string[];
}

/**
 * A learning path as the visualisation library draws it, plus the two
 * backend facts it has no field for. Kept inside `learningPath` because the
 * backend stores that object as JSON, so saved paths keep them too.
 */
export interface EduflexCourse extends LPCourse {
  /** Prerequisite items no offered course teaches; the path assumes the learner has them (D33). */
  assumed_background?: string[];
  /** On a bridge course: the title of the later course it unlocks (its prerequisites); else null. Older paths have none. */
  unlocks?: string | null;
  /** The course's credits as the catalogue lists them, e.g. "5 EC", "2,5 EC" or "" (none listed). */
  credits?: string;
}

export interface EduflexLearningPath extends LearningPath {
  courses: EduflexCourse[];
  /** Target skills no course on the path teaches. */
  skills_missing?: string[];
  /** Skills the model read from the learner's text: what they have and what they aim for. */
  current_skills?: string[];
  target_skills?: string[];
  /** What a corrected path is rebuilt from (D37); paths saved before have neither. */
  learner_text?: string;
  level?: string | null;
  /** The trace of the call that made the path; feedback refers to it (D39). Older paths have none. */
  trace_id?: string | null;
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
  /** The catalogue's text, e.g. "5 EC", "2,5 EC" or "". */
  credits: string | null;
  /** Study hours from the credits (28 per EC); null when no credits are listed (F33). */
  duration: number | null;
  /** The course link (the course's `url` column). */
  uri: string | null;
  /** Older responses sent the link as `url`; read only as a fallback. */
  url?: string;
  organization?: string | null;
  assumed_background?: string[];
  /** Title of the locked course a bridge step was taken for; null on other steps. Older replies have none. */
  unlocks?: string | null;
}

/**
 * ok: a path was built. no_learning_goal: no target skills were found
 * (off-topic or too vague text). no_matching_courses: a learning goal, but no
 * course teaches it. no_change: a follow-up in a conversation that asks for no
 * change (greeting, thanks, a question about the tool; D45), so no new path.
 */
export type GenerateStatus = 'ok' | 'no_learning_goal' | 'no_matching_courses' | 'no_change';

export interface PlotResponse {
  title: string;
  description: string;
  current_skills: string[];
  skills_covered: string[];
  skills_missing: string[];
  target_skills: string[];
  trajectory: CourseTrajectory[];
  status?: GenerateStatus;
  /** A question or hint for the learner when the status is no_learning_goal or no_change, else null. */
  clarification?: string | null;
  session_id?: string | null;
  /** The learner's level the model read (beginner / intermediate / advanced), or null. */
  level?: string | null;
  /**
   * The learner's own text the path was built from. /generate/refine replies
   * carry it; for /generate replies the app adds the text it sent.
   */
  learner_text?: string;
  /** The OpenTelemetry trace of this call, or null when tracing is off (D39). */
  trace_id?: string | null;
}

/** Feedback on a generated path (D39): what the browser sends to POST /feedback. */
export interface PathFeedbackRequest {
  rating: 1 | -1;
  reason: string | null;
  trace_id: string | null;
  course_titles: string[];
  target_title: string;
  learner_text: string | null;
}

/** What this browser remembers about feedback it gave on a path. */
export interface PathFeedbackRecord {
  id: string;
  rating: 1 | -1;
  reason: string | null;
}

/** The learner's corrections to a path (D37). Courses are named by title. */
export interface PathCorrections {
  known_skills: string[];
  excluded_courses: string[];
  completed_courses: string[];
}

/** One of the learner's chat sessions, as `GET /chat/sessions` lists it (D30). */
export interface ChatSessionSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  turns: number;
  /** Replies in the session that hold a path; a turn answered without courses is not one. */
  paths: number;
}

/** A stored message: the learner's text, or the `/generate` reply it got. */
export type ChatMessage =
  | { role: 'user'; content: string; created_at: string }
  | { role: 'assistant'; content: PlotResponse; created_at: string };

export interface ChatSessionDetail extends Omit<ChatSessionSummary, 'turns' | 'paths'> {
  messages: ChatMessage[];
}

/** Request numbers for one group (all, a route or a day) in the monitoring summary (D47). */
export interface MonitoringStats {
  requests: number;
  failed: number;
  failed_share: number | null;
  duration_ms_p50: number | null;
  duration_ms_p95: number | null;
  llm_ms_p50: number | null;
  llm_ms_p95: number | null;
  llm_calls: number;
  prompt_tokens: number;
  completion_tokens: number;
  tokens_per_request: number | null;
}

/** `GET /api/admin/metrics` (admins only, D47). */
export interface MonitoringSummary {
  window: { days: number; from: string; to: string };
  totals: MonitoringStats;
  routes: Record<string, MonitoringStats>;
  daily: (MonitoringStats & { date: string })[];
  outcomes: Record<string, number>;
  path_status: Record<string, number>;
  follow_up: Record<string, number>;
  logged_in_share: number | null;
  feedback: { up: number; down: number; down_share: number | null; with_reason: number };
}

/** Longest description `POST /generate` accepts, in characters (D27). */
export const MAX_DESCRIPTION_LENGTH = 24000;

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
  /** The author's level; "unknown" keeps the stored one (backend `set_author_level`). */
  difficulty: CourseDifficulty;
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
  /** True for admins: they may edit and delete any course, profile or path (D34). */
  is_admin?: boolean;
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
