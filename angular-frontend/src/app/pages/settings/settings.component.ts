import { Component, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { SettingsService } from '../../services/settings.service';
import { MangaService } from '../../services/manga.service';
import { AuthService } from '../../services/auth.service';
import { API } from '../../services/api';
@Component({
  selector: 'app-settings',
  standalone: false,
  template: `<section class="settings-page">
    <h1>{{ 'Cài đặt' | translate }}</h1>
    <label
      >{{ 'Ngôn ngữ' | translate
      }}<select
        [ngModel]="settings.value().locale"
        (ngModelChange)="settings.update({ locale: $event })"
      >
        <option value="vi">{{ 'Tiếng Việt' | translate }}</option>
        <option value="en">English</option>
        <option value="ja">日本語</option>
        <option value="zh">简体中文</option>
      </select></label
    >
    <h2>{{ 'Trình đọc mặc định' | translate }}</h2>
    <label
      >{{ 'Chế độ đọc' | translate
      }}<select
        [ngModel]="settings.value().mode"
        (ngModelChange)="settings.update({ mode: $event })"
      >
        <option value="vertical">{{ 'Cuộn dọc' | translate }}</option>
        <option value="single">{{ 'Từng trang' | translate }}</option>
        <option value="double">{{ 'Hai trang' | translate }}</option>
      </select></label
    ><label
      >{{ 'Hướng đọc' | translate
      }}<select
        [ngModel]="settings.value().direction"
        (ngModelChange)="settings.update({ direction: $event })"
      >
        <option value="ltr">{{ 'Trái sang phải' | translate }}</option>
        <option value="rtl">{{ 'Phải sang trái' | translate }}</option>
      </select></label
    ><label
      ><span>{{ 'Tự sang chương kế tiếp' | translate }}</span
      ><input
        type="checkbox"
        [ngModel]="settings.value().autoNext"
        (ngModelChange)="settings.update({ autoNext: $event })" /></label
    ><label
      ><span>{{ 'Thông báo chương mới' | translate }}</span
      ><input
        type="checkbox"
        [ngModel]="settings.value().notifications"
        (ngModelChange)="settings.update({ notifications: $event })" /></label
    ><button (click)="settings.reset()">{{ 'Khôi phục cài đặt mặc định' | translate }}</button>
    <p role="status">{{ settings.message() | translate }}</p>
    <h2>{{ 'Thư viện và kết nối' | translate }}</h2>
    <div *ngIf="auth.isLoggedIn()">
      <button (click)="library.sync()">{{ 'Đồng bộ ngay' | translate }}</button
      ><button (click)="library.importGuest()">
        {{ 'Nhập yêu thích/lịch sử của khách trên thiết bị' | translate }}
      </button>
      <p>{{ library.syncMessage() | translate }}</p>
    </div>
    <button (click)="checkNetwork()">{{ 'Kiểm tra kết nối API' | translate }}</button>
    <p role="status">{{ network() | translate }}</p>
    <a routerLink="/offline">{{ 'Quản lý truyện offline ›' | translate }}</a
    ><a routerLink="/about">{{ 'Về Raiku ›' | translate }}</a
    ><a href="https://manga-raiku.github.io/term-of-use" target="_blank" rel="noopener">{{
      'Điều khoản sử dụng ↗' | translate
    }}</a
    ><a href="https://manga-raiku.github.io/privacy-policy" target="_blank" rel="noopener">{{
      'Chính sách riêng tư ↗' | translate
    }}</a>
  </section>`,
  styles: [
    `
      .settings-page {
        max-width: 720px;
        margin: auto;
        padding: 30px 20px;
      }
      .settings-page h1 {
        font-size: 26px;
      }
      .settings-page h2 {
        font-size: 18px;
        margin: 28px 0 12px;
      }
      .settings-page label {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 16px 0;
        border-bottom: 1px solid #ffffff10;
        gap: 16px;
      }
      .settings-page select {
        background: #1c1e24;
        border-radius: 8px;
        padding: 8px;
      }
      .settings-page input {
        accent-color: var(--sakura);
      }
      .settings-page button,
      .settings-page > a {
        display: block;
        padding: 12px 0;
        color: var(--sakura);
        text-align: left;
      }
      .settings-page p {
        font-size: 12px;
        color: #aaa;
      }
    `,
  ],
})
export class SettingsComponent {
  network = signal('');
  constructor(
    public settings: SettingsService,
    public library: MangaService,
    public auth: AuthService,
    private http: HttpClient,
  ) {}
  checkNetwork() {
    this.network.set('Đang kiểm tra…');
    const start = performance.now();
    this.http
      .get(API + '/health')
      .subscribe({
        next: () =>
          this.network.set(
            'API và cơ sở dữ liệu hoạt động · ' + Math.round(performance.now() - start) + ' ms',
          ),
        error: () => this.network.set('Không kết nối được API. Kiểm tra mạng và dịch vụ Flask.'),
      });
  }
}
