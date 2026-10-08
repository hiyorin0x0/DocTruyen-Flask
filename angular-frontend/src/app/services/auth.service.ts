import { Injectable, signal } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { BehaviorSubject, Observable } from 'rxjs';
import { tap } from 'rxjs/operators';
import { API } from './api';
export interface User {
  id: string;
  email: string;
  full_name?: string;
  avatar_url?: string;
  birthday?: string | null;
  genre?: boolean | null;
  role?: 'reader' | 'editor' | 'admin';
}
@Injectable({ providedIn: 'root' })
export class AuthService {
  private currentUserSubject = new BehaviorSubject<User | null>(this.loadUser());
  currentUser$ = this.currentUserSubject.asObservable();
  user = signal<User | null>(this.currentUserSubject.value);
  private loadUser(): User | null {
    try {
      return JSON.parse(localStorage.getItem('raiku_user') || 'null');
    } catch {
      return null;
    }
  }
  constructor(private http: HttpClient) {
    const checkedToken = this.token;
    if (checkedToken)
      this.http.get<User>(API + '/auth/me', { headers: this.headers }).subscribe({
        next: (u) => {
          if (this.token === checkedToken) this.storeUser(u);
        },
        error: (e) => {
          if (this.token === checkedToken && (e.status === 401 || e.status === 422)) this.clear();
        },
      });
  }
  get token(): string | null {
    try {
      return localStorage.getItem('raiku_token');
    } catch {
      return null;
    }
  }
  get headers(): HttpHeaders {
    return new HttpHeaders(this.token ? { Authorization: 'Bearer ' + this.token } : {});
  }
  get currentUser(): User | null {
    return this.user();
  }
  isLoggedIn(): boolean {
    return !!this.token && !!this.user();
  }
  refreshUser(): Observable<User> {
    return this.http
      .get<User>(API + '/auth/me', { headers: this.headers })
      .pipe(tap((user) => this.storeUser(user)));
  }
  private storeUser(user: User): void {
    localStorage.setItem('raiku_user', JSON.stringify(user));
    this.user.set(user);
    this.currentUserSubject.next(user);
  }
  login(email: string, password: string): Observable<{ access_token: string; user: User }> {
    return this.http
      .post<{ access_token: string; user: User }>(API + '/auth/login', { email, password })
      .pipe(
        tap((res) => {
          localStorage.setItem('raiku_token', res.access_token);
          this.storeUser(res.user);
        }),
      );
  }
  oauthProviders() {
    return this.http.get<{ data: { id: string; enabled: boolean }[]; password_reset: boolean }>(
      API + '/auth/oauth/providers',
    );
  }
  exchangeOAuth(ticket: string) {
    return this.http
      .post<{ access_token: string; user: User }>(API + '/auth/oauth/exchange', { ticket })
      .pipe(
        tap((res) => {
          localStorage.setItem('raiku_token', res.access_token);
          this.storeUser(res.user);
        }),
      );
  }
  register(email: string, password: string, full_name = ''): Observable<any> {
    return this.http.post(API + '/auth/register', { email, password, full_name });
  }
  updateProfile(value: Partial<User>): Observable<User> {
    return this.http
      .put<User>(API + '/auth/profile', value, { headers: this.headers })
      .pipe(tap((u) => this.storeUser(u)));
  }
  changePassword(current_password: string, password: string) {
    return this.http.put(
      API + '/auth/password',
      { current_password, password },
      { headers: this.headers },
    );
  }
  forgotPassword(email: string) {
    return this.http.post<{ message: string }>(API + '/auth/forgot-password', { email });
  }
  resetPassword(token: string, password: string) {
    return this.http.post<{ message: string }>(API + '/auth/reset-password', { token, password });
  }
  clear(): void {
    localStorage.removeItem('raiku_token');
    localStorage.removeItem('raiku_user');
    this.user.set(null);
    this.currentUserSubject.next(null);
  }
  logout(): void {
    const headers = this.headers;
    this.clear();
    this.http.post(API + '/auth/logout', {}, { headers }).subscribe({ error: () => {} });
  }
}
