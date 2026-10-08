import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AuthService } from './auth.service';
import { SettingsService } from './settings.service';
import { API } from './api';
export interface Notice {
  id: string;
  title: string;
  desc: string;
  time: string;
  read: boolean;
  manga_id: string;
}
@Injectable({ providedIn: 'root' })
export class NotificationService {
  items = signal<Notice[]>([]);
  error = signal('');
  constructor(
    private http: HttpClient,
    private auth: AuthService,
    private settings: SettingsService,
  ) {
    this.auth.currentUser$.subscribe(() => {
      this.items.set([]);
      this.refresh();
    });
    setInterval(() => {
      if (!document.hidden) this.refresh();
    }, 60000);
  }
  refresh() {
    if (!this.auth.isLoggedIn() || !this.settings.value().notifications) {
      this.items.set([]);
      return;
    }
    const uid = this.auth.currentUser?.id;
    this.http
      .get<{ data: Notice[] }>(API + '/notifications', { headers: this.auth.headers })
      .subscribe({
        next: (r) => {
          if (uid === this.auth.currentUser?.id) {
            this.items.set(r.data);
            this.error.set('');
          }
        },
        error: () => this.error.set('Không tải được thông báo'),
      });
  }
  markRead(ids: string[]) {
    if (!ids.length || !this.auth.isLoggedIn()) return;
    const uid = this.auth.currentUser?.id;
    this.http.put(API + '/notifications/read', { ids }, { headers: this.auth.headers }).subscribe({
      next: () => {
        if (uid === this.auth.currentUser?.id)
          this.items.update((items) =>
            items.map((n) => (ids.includes(n.id) ? { ...n, read: true } : n)),
          );
      },
      error: () => this.error.set('Chưa lưu được trạng thái đã đọc'),
    });
  }
}
