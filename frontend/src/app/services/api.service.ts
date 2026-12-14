import { Inject, inject, Injectable, PLATFORM_ID } from '@angular/core';
import { EMPTY, Observable, catchError, filter, finalize, map, tap, throwError } from 'rxjs';
import {
  HttpClient,
  HttpErrorResponse,
  HttpEventType,
  HttpHeaders,
  HttpResponse,
} from '@angular/common/http';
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
  MonitoringSummary,
  PathCorrections,
  PathFeedbackRequest,
  ProfileSkillSuggestionRequest,
  ProfileSkillSuggestionResponse,
} from '../models';
import { isPlatformBrowser } from '@angular/common';
import { ChatSessionService } from './chat-session.service';
import { GenerationProgressService, GenerationStage } from './generation-progress.service';
import { parseGenerateStream } from '../utils/utils';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root',
})
export class ApiService {
  private readonly isBrowser: boolean;
  readonly http = inject(HttpClient);
  private readonly chatSession = inject(ChatSessionService);
  private readonly progress = inject(GenerationProgressService);

  private readonly baseUrl = environment.apiUrl + '/v1';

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
  setPathProgress(
    pathId: string,
    completed: string[],
  ): Observable<{ completed_courses: string[] }> {
    return this.put<{ completed_courses: string[] }>(`/paths/${pathId}/progress`, {
      completed_courses: completed,
    });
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
   * A follow-up message in an existing chat session (D43): the backend reads
   * the session's earlier learner messages with it. Sent to /generate/stream
   * (stages go to GenerationProgressService). Unlike generate(), a deleted
   * session (404 session_not_found) is not retried without it, because the
   * follow-up means nothing without its conversation; the error is passed on.
   */
  followUp(text: string, sessionId: string): Observable<PlotResponse> {
    return this.postStream('/generate/stream', { description: text, session_id: sessionId }).pipe(
      tap((response) => this.chatSession.remember(response)),
      map((response) => ({ ...response, learner_text: response.learner_text ?? text })),
    );
  }

  /**
   * POST /generate for a complete request (home card, drawer). Each one starts
   * a new chat session (D46): follow-ups are typed in History (D44), since the
   * model reads a session's earlier messages (D43). For logged-in learners the
   * reply's session becomes the current one, so corrections of this path
   * (refinePath) join its conversation. Sent to /generate/stream, which
   * reports each stage (D40).
   */
  private generate(description: string): Observable<PlotResponse> {
    // The reply does not repeat the learner's text; keep it for corrections (D37)
    return this.inSession('/generate/stream', { description }, null, (url, body) =>
      this.postStream(url, body),
    ).pipe(
      map((response) => ({ ...response, learner_text: response.learner_text ?? description })),
    );
  }

  /**
   * POST to /generate/stream (D40). Each stage it reports goes to
   * GenerationProgressService while the request runs. Answers like a
   * /generate call: the reply when the result's status is 200, otherwise an
   * HttpErrorResponse with the status and body /generate would have given,
   * so callers handle errors (Retry on 503/504, 404 session_not_found) as
   * before.
   */
  private postStream(endpoint: string, body: object): Observable<PlotResponse> {
    const url = `${this.baseUrl}${endpoint}`;
    return this.ssrSafe(() => {
      this.progress.stage.set(null);
      return this.http
        .post(url, body, {
          headers: this.headers,
          withCredentials: true,
          observe: 'events',
          reportProgress: true,
          responseType: 'text',
        })
        .pipe(
          tap((event) => {
            if (event.type !== HttpEventType.DownloadProgress) return;
            const stage = parseGenerateStream(event.partialText ?? '').stage;
            if (stage) this.progress.stage.set(stage as GenerationStage);
          }),
          filter((event): event is HttpResponse<string> => event.type === HttpEventType.Response),
          map((response) => {
            const { result } = parseGenerateStream(`${response.body ?? ''}\n`);
            if (!result) {
              throw new HttpErrorResponse({
                status: 502,
                statusText: 'Bad Gateway',
                url,
                error: { error: 'The answer was cut off. Please try again.' },
              });
            }
            if (result.status !== 200) {
              throw new HttpErrorResponse({ status: result.status, url, error: result.body });
            }
            return result.body as PlotResponse;
          }),
          // Errors sent before the stream started (400, 404, 429) have a JSON text body
          catchError((err) => throwError(() => withJsonBody(err))),
          finalize(() => this.progress.stage.set(null)),
        );
    });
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

  /**
   * A /generate-style request in a chat session. A deleted session (404
   * session_not_found) is dropped and the request sent once more without it,
   * which starts a new session.
   */
  private inSession(
    url: string,
    body: object,
    sessionId: string | null,
    post: (url: string, body: object) => Observable<PlotResponse> = (u, b) =>
      this.post<PlotResponse>(u, b),
  ): Observable<PlotResponse> {
    const send = (id: string | null) => post(url, id ? { ...body, session_id: id } : body);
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

  /** Monitoring summary over the last `days` days (admins only, D47). */
  getMonitoringSummary(days: number): Observable<MonitoringSummary> {
    return this.get<MonitoringSummary>('/admin/metrics', { days });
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

/** An HttpErrorResponse whose text body is JSON, with the body parsed (as with JSON requests). */
function withJsonBody(err: unknown): unknown {
  if (!(err instanceof HttpErrorResponse) || typeof err.error !== 'string') return err;
  try {
    return new HttpErrorResponse({
      error: JSON.parse(err.error),
      headers: err.headers,
      status: err.status,
      statusText: err.statusText,
      url: err.url ?? undefined,
    });
  } catch {
    return err;
  }
}
