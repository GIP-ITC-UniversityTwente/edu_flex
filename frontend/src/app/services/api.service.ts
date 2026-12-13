import { Inject, inject, Injectable, PLATFORM_ID } from '@angular/core';
import { EMPTY, Observable, map } from 'rxjs';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { API_BASE } from '../constants';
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
  ProfileSkillSuggestionRequest,
  ProfileSkillSuggestionResponse,
} from '../models';
import { isPlatformBrowser } from '@angular/common';

@Injectable({
  providedIn: 'root',
})
export class ApiService {
  private readonly isBrowser: boolean;
  readonly http = inject(HttpClient);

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
    // API_BASE + '/courses/run?page=1&pageSize=10000'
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

  generateFromDescriptions(current: string, target: string): Observable<PlotResponse> {
    return this.post<PlotResponse>('/generate', {
      description: `My current profile is ${current}. I would like my target profile to be ${target}`,
    });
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
