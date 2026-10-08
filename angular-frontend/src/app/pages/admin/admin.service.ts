import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../services/auth.service';
import { API } from '../../services/api';

export interface CmsPage {
  id?: string;
  image_url: string;
  page_number?: number;
}
export interface CmsChapter {
  id: string;
  manga_id: string;
  title: string;
  chapter_number: number;
  published: boolean;
  archived: boolean;
  version: number;
  page_count: number;
  images?: CmsPage[];
}
export interface CmsManga {
  id: string;
  title: string;
  description: string;
  author: string;
  genres: string;
  status: string;
  cover_image_url: string;
  published: boolean;
  archived: boolean;
  version: number;
  chapter_count: number;
  chapters?: CmsChapter[];
}
export interface CmsList<T> {
  data: T[];
  total: number;
  pages: number;
  page: number;
}
export interface CmsUser {
  id: string;
  email: string;
  name: string;
  role: 'reader' | 'editor' | 'admin';
}
export interface CmsComment {
  id: string;
  body: string;
  manga_title: string;
  email: string;
  hidden: boolean;
}
export interface CmsAudit {
  id: number;
  action: string;
  email: string;
  target_id: string;
  target_title: string;
  created_at: string;
}
export interface CmsDashboard {
  mangas: number;
  published: number;
  chapters: number;
  users: number;
  comments: number;
  media: number;
  media_bytes: number;
  role: string;
}
@Injectable({ providedIn: 'root' })
export class AdminService {
  private http = inject(HttpClient);
  private auth = inject(AuthService);
  get<T>(path: string) {
    return this.http.get<T>(API + '/admin' + path, { headers: this.auth.headers });
  }
  post<T>(path: string, value: unknown) {
    return this.http.post<T>(API + '/admin' + path, value, { headers: this.auth.headers });
  }
  put<T>(path: string, value: unknown) {
    return this.http.put<T>(API + '/admin' + path, value, { headers: this.auth.headers });
  }
  upload(files: File[]) {
    const form = new FormData();
    files.forEach((f) => form.append('files', f, f.name));
    return this.post<{ data: { url: string; filename: string }[] }>('/media', form);
  }
}
