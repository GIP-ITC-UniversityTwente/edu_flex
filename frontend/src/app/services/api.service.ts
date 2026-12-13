import { Inject, inject, Injectable, PLATFORM_ID } from '@angular/core';
import { EMPTY, Observable, catchError, map, tap, throwError } from 'rxjs';
import { HttpClient, HttpErrorResponse, HttpHeaders } from '@angular/common/http';
import { OccupationalProfile } from '../utils/interfaces';
import { Concept, Course, LearningPath } from 'spacesuite-learning-path-vis-lib';
import {
  CourseRequest,
  CourseResponse,
  PlotResponse,
  ProfileUploadRequest,
  ProfileResponse,
  SkillSuggestionRequest,
  SkillSuggestionResponse,
  CareerRoute,
  ChatSessionDetail,
  ChatSessionSummary,
  EduflexLearningPath,
  PathCorrections, PathFeedbackRequest,
  ProfileSkillSuggestionRequest,
  ProfileSkillSuggestionResponse,
} from '../models';
import { isPlatformBrowser } from '@angular/common';
import { ChatSessionService } from './chat-session.service';

@Injectable({
  providedIn: 'root',
})
export class ApiService {
  private readonly isBrowser: boolean;
  readonly http = inject(HttpClient);
  private readonly chatSession = inject(ChatSessionService);

  // readonly baseUrl = 'https://gip.itc.utwente.nl/ollama/api';

  readonly baseUrl = '/api/api';

  constructor(@Inject(PLATFORM_ID) private platformId: object) {
    this.isBrowser = isPlatformBrowser(this.platformId);
  }

  private get headers(): HttpHeaders {
    return new HttpHeaders({
      'Content-Type': 'application/json',
    });
  }

  /**
   * Returns EMPTY on the server so the SSR route-extraction worker
   * never fires real HTTP calls that would time out during ng build.
   */
  private ssrSafe<T>(call: () => Observable<T>): Observable<T> {
    return this.isBrowser ? call() : EMPTY;
  }

  /** POST request */
  post<T>(endpoint: string, body: any): Observable<T> {
    return this.ssrSafe(() =>
      this.http.post<T>(`${this.baseUrl}${endpoint}`, body, {
        headers: this.headers,
        withCredentials: true,
      }),
    );
  }

  /** GET request */
  get<T>(endpoint: string, params?: any): Observable<T> {
    return this.ssrSafe(() =>
      this.http.get<T>(`${this.baseUrl}${endpoint}`, { withCredentials: true, params }),
    );
  }

  /** DELETE request */
  delete<T>(endpoint: string): Observable<T> {
    return this.ssrSafe(() =>
      this.http.delete<T>(`${this.baseUrl}${endpoint}`, {
        headers: this.headers,
        withCredentials: true,
      }),
    );
  }

  /** PUT request */
  put<T>(endpoint: string, body: any): Observable<T> {
    return this.ssrSafe(() =>
      this.http.put<T>(`${this.baseUrl}${endpoint}`, body, {
        headers: this.headers,
        withCredentials: true,
      }),
    );
  }

  /** PUT request */
  patch<T>(endpoint: string, body: any): Observable<T> {
    return this.ssrSafe(() =>
      this.http.patch<T>(`${this.baseUrl}${endpoint}`, body, {
        headers: this.headers,
        withCredentials: true,
      }),
    );
  }

  getCourses(): Observable<any[]> {
    return this.get<any[]>('/courses');
  }

  getCourse(courseId: string): Observable<any> {
    return this.get<any>(`/courses/${courseId}`);
  }

  uploadProfile(request: ProfileUploadRequest): Observable<ProfileResponse> {
    const formData = new FormData();
    formData.append('file', request.file);
    return this.ssrSafe(() =>
      this.http
        .post<ProfileResponse>(`${this.baseUrl}/profiles/import`, formData, {
          withCredentials: true,
        })
        .pipe(map((res) => res)),
    );
  }

  addProfile(request: OccupationalProfile): Observable<OccupationalProfile> {
    return this.post<OccupationalProfile>('/profiles', request).pipe(map((res) => res));
  }

  updateProfile(profileId: string, request: OccupationalProfile): Observable<OccupationalProfile> {
    return this.put<OccupationalProfile>(`/profiles/${profileId}`, request).pipe(map((res) => res));
  }

  deleteProfile(profileId: string): Observable<any> {
    return this.delete<any>(`/profiles/${profileId}`);
  }

  getOccupationalProfiles(): Observable<OccupationalProfile[]> {
    return this.get<OccupationalProfile[]>('/profiles');
  }

  getOccupationalProfile(profileId: string): Observable<OccupationalProfile> {
    return this.get<OccupationalProfile>(`/profiles/${profileId}`);
  }

  suggestProfileSkills(
    request: ProfileSkillSuggestionRequest,
  ): Observable<ProfileSkillSuggestionResponse> {
    return this.post<Partial<ProfileSkillSuggestionResponse>>(
      '/profile/generate/skills',
      request,
    ).pipe(
      map((res) => ({
        skills: Array.isArray(res?.skills) ? res.skills : [],
      })),
    );
  }

  addPath(request: CareerRoute): Observable<CareerRoute> {
    return this.post<CareerRoute>('/paths', request).pipe(map((res) => res));
  }

  getPaths(): Observable<CareerRoute[]> {
    return this.get<CareerRoute[]>('/paths');
  }

  getPath(pathId: string): Observable<CareerRoute> {
    return this.get<CareerRoute>(`/paths/${pathId}`);
  }

  publishPath(pathId: string, is_public: boolean): Observable<CareerRoute> {
    return this.patch<CareerRoute>(`/paths/${pathId}`, { is_public: is_public }).pipe(
      map((res) => res),
    );
  }

  /** Replace the courses the owner finished on a saved path (D38). */
  setPathProgress(pathId: string, completed: string[]): Observable<{ completed_courses: string[] }> {
    return this.put<{ completed_courses: string[] }>(`/paths/${pathId}/progress`, { completed_courses: completed });
  }

  /** Thumbs up or down on a generated path (D39); answers the feedback id. */
  sendFeedback(feedback: PathFeedbackRequest): Observable<{ id: string }> {
    return this.post<{ id: string }>('/feedback', feedback);
  }

  /** Change feedback this browser gave earlier, by its id. */
  updateFeedback(id: string, rating: 1 | -1, reason: string | null): Observable<{ id: string }> {
    return this.put<{ id: string }>(`/feedback/${id}`, { rating, reason });
  }

  deletePath(pathId: string): Observable<any> {
    return this.delete<any>(`/paths/${pathId}`);
  }

  validateAndParsePath(json: unknown): LearningPath {
    const obj = json as Record<string, unknown>;
    if (
      !obj['label'] ||
      !obj['description'] ||
      !Array.isArray(obj['courses']) ||
      !Array.isArray(obj['concepts'])
    ) {
      throw new Error('Invalid structure');
    }
    return {
      id: (obj['id'] as string) ?? crypto.randomUUID(),
      duration: (obj['estimatedDuration'] as string) ?? 'Unknown',
      label: (obj['label'] as string) ?? '',
      description: (obj['description'] as string) ?? '',
      courses: (obj['courses'] as Course[]) ?? [],
      concepts: (obj['concepts'] as Concept[]) ?? [],
    };
  }

  suggestSkills(request: SkillSuggestionRequest): Observable<SkillSuggestionResponse> {
    return this.post<Partial<SkillSuggestionResponse>>('/generate/skills', request).pipe(
      map((res) => ({
        skills: Array.isArray(res?.skills) ? res.skills : [],
        prerequisite_skills: Array.isArray(res?.prerequisite_skills) ? res.prerequisite_skills : [],
      })),
    );
  }

  addCourse(request: CourseRequest): Observable<CourseResponse> {
    return this.post<CourseResponse>('/courses', request).pipe(map((res) => res));
  }

  updateCourse(courseId: string, request: CourseRequest): Observable<CourseResponse> {
    return this.put<CourseResponse>(`/courses/${courseId}`, request).pipe(map((res) => res));
  }

  deleteCourse(courseId: string): Observable<any> {
    return this.delete<any>(`/courses/${courseId}`);
  }

  /** The text sent as `description` to `POST /generate`; its length is what the 24,000 limit counts. */
  buildDescription(current: string, target: string): string {
    return `My current profile is ${current}. I would like my target profile to be ${target}`;
  }

  generateFromDescriptions(current: string, target: string): Observable<PlotResponse> {
    return this.generate(this.buildDescription(current, target));
  }

  /**
   * POST /generate, adding the turn to the current chat session (D30). The
   * backend stores turns only for logged-in learners and ignores the id for
   * anonymous ones. A deleted session (404 session_not_found) is dropped and
   * the request sent once more without it, which starts a new session.
   */
  private generate(description: string): Observable<PlotResponse> {
    // The reply does not repeat the learner's text; keep it for corrections (D37)
    return this.inSession('/generate', { description }, this.chatSession.currentId()).pipe(
      map((response) => ({ ...response, learner_text: response.learner_text ?? description })),
    );
  }

  /**
   * POST /generate/refine (D37): the path rebuilt with the learner's
   * corrections, without asking the model again. Uses the path's skills,
   * level and the learner's text; the turn goes to `sessionId` (default: the
   * current chat session).
   */
  refinePath(
    path: EduflexLearningPath,
    corrections: PathCorrections,
    sessionId: string | null = this.chatSession.currentId(),
  ): Observable<PlotResponse> {
    return this.inSession(
      '/generate/refine',
      {
        description: path.learner_text ?? '',
        title: path.label,
        summary: path.description ?? '',
        level: path.level ?? null,
        current_skills: path.current_skills ?? [],
        target_skills: path.target_skills ?? [],
        ...corrections,
      },
      sessionId,
    );
  }

  /** A /generate-style request in a chat session; see generate() for the 404 retry. */
  private inSession(url: string, body: object, sessionId: string | null): Observable<PlotResponse> {
    const send = (id: string | null) =>
      this.post<PlotResponse>(url, id ? { ...body, session_id: id } : body);
    return send(sessionId).pipe(
      catchError((err) => {
        if (
          sessionId &&
          err instanceof HttpErrorResponse &&
          err.status === 404 &&
          err.error?.reason === 'session_not_found'
        ) {
          this.chatSession.clear();
          return send(null);
        }
        return throwError(() => err);
      }),
      tap((response) => this.chatSession.remember(response)),
    );
  }

  /** The logged-in learner's chat sessions, most recently used first. */
  getChatSessions(): Observable<ChatSessionSummary[]> {
    return this.get<{ sessions: ChatSessionSummary[] }>('/chat/sessions').pipe(
      map((res) => res?.sessions ?? []),
    );
  }

  /** One session with its messages; assistant messages hold the `/generate` reply. */
  getChatSession(sessionId: string): Observable<ChatSessionDetail> {
    return this.get<ChatSessionDetail>(`/chat/sessions/${sessionId}`);
  }

  deleteChatSession(sessionId: string): Observable<{ status: string; id: string }> {
    return this.delete<{ status: string; id: string }>(`/chat/sessions/${sessionId}`);
  }

  generateFromProfiles(
    source: OccupationalProfile[],
    target: OccupationalProfile,
  ): Observable<PlotResponse> {
    const sourceTitles = source.map((prof) => prof.title).join(', ');
    const sourceSkills: string[] = [];
    source.forEach((prof) => {
      if (prof.skills && prof.skills.length > 0) {
        sourceSkills.push(...prof.skills);
      }
    });
    return this.generateFromDescriptions(
      sourceTitles + (sourceSkills.length ? ` with skills: ${sourceSkills.join(', ')}` : ''),
      target.title + (target.skills?.length ? ` with skills: ${target.skills.join(', ')}` : ''),
    );
  }
}
