import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AuthService } from './auth.service';
import { API } from './api';
export interface ReaderPreferences {
  mode: 'vertical' | 'single' | 'double';
  direction: 'ltr' | 'rtl';
  width: number;
  zoom: number;
  brightness: number;
  autoNext: boolean;
  notifications: boolean;
  locale: 'vi' | 'en' | 'ja' | 'zh';
}
const defaults: ReaderPreferences = {
  mode: 'vertical',
  direction: 'ltr',
  width: 800,
  zoom: 100,
  brightness: 100,
  autoNext: false,
  notifications: true,
  locale: 'vi',
};
@Injectable({ providedIn: 'root' })
export class SettingsService {
  value = signal<ReaderPreferences>({ ...defaults });
  message = signal('');
  private key = 'raiku_settings_guest';
  private saving = new Set<string>();
  constructor(
    private http: HttpClient,
    private auth: AuthService,
  ) {
    this.auth.currentUser$.subscribe((user) => {
      const key = 'raiku_settings_' + (user?.id || 'guest');
      this.key = key;
      let cached = {};
      try {
        cached = JSON.parse(localStorage.getItem(key) || '{}');
      } catch {}
      this.value.set({ ...defaults, ...cached });
      document.documentElement.lang = this.value().locale;
      if (user) {
        if (localStorage.getItem(key + '_dirty')) this.save();
        else
          this.http
            .get<Partial<ReaderPreferences>>(API + '/settings', { headers: this.auth.headers })
            .subscribe({
              next: (s) => {
                if (this.key === key && !localStorage.getItem(key + '_dirty'))
                  this.apply({ ...defaults, ...s });
              },
              error: () => {},
            });
      }
    });
    window.addEventListener('online', () => {
      if (localStorage.getItem(this.key + '_dirty')) this.save();
    });
  }
  private apply(value: ReaderPreferences) {
    this.value.set(value);
    localStorage.setItem(this.key, JSON.stringify(value));
    document.documentElement.lang = value.locale;
  }
  update(value: Partial<ReaderPreferences>) {
    this.apply({ ...this.value(), ...value });
    this.save();
  }
  save() {
    if (!this.auth.isLoggedIn()) return;
    const key = this.key;
    localStorage.setItem(key + '_dirty', '1');
    if (this.saving.has(key)) return;
    this.saving.add(key);
    const value = { ...this.value() };
    const serialized = JSON.stringify(value);
    this.http.put(API + '/settings', value, { headers: this.auth.headers }).subscribe({
      next: () => {
        this.saving.delete(key);
        if (this.key !== key) return;
        if (JSON.stringify(this.value()) !== serialized) {
          this.save();
          return;
        }
        localStorage.removeItem(key + '_dirty');
        this.message.set('Đã lưu cài đặt');
      },
      error: () => {
        this.saving.delete(key);
        if (this.key === key) this.message.set('Đã lưu trên thiết bị, chờ đồng bộ');
      },
    });
  }
  reset() {
    this.update({ ...defaults });
  }
}
