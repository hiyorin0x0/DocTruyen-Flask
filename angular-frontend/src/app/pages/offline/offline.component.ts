import { Component, OnInit, signal } from '@angular/core';
import { OfflineService } from '../../services/offline.service';
@Component({
  selector: 'app-offline',
  standalone: false,
  template: `<section class="catalog-page">
    <app-library-nav></app-library-nav>
    <h1 class="text-2xl mb-4">{{ 'Truyện đã tải xuống' | translate }}</h1>
    <p class="text-sm text-gray-400 mb-5">
      {{
        'Các chương được lưu trên thiết bị này. Xóa dữ liệu trình duyệt sẽ xóa các bản tải xuống.'
          | translate
      }}
    </p>
    <p *ngIf="error()" role="alert">{{ error() }}</p>
    <p *ngIf="!offline.downloads().length" class="page-state">
      {{ 'Chưa tải chương nào. Mở cài đặt trình đọc để tải chương.' | translate }}
    </p>
    <article *ngFor="let item of offline.downloads()" class="download-row">
      <div>
        <h2>{{ item.manga.title }}</h2>
        <p>{{ item.chapter.title }}</p>
        <small
          >{{ item.pages.length }} trang · {{ item.bytes / 1048576 | number: '1.1-1' }} MB</small
        >
      </div>
      <a
        class="pill-button"
        [routerLink]="['/comic', item.manga.id, 'chap-' + item.chapter.id]"
        [queryParams]="{ offline: 1 }"
        >{{ 'Đọc' | translate }}</a
      ><button (click)="remove(item.key)">{{ 'Xóa bản tải' | translate }}</button>
    </article>
    <p class="text-gray-400 text-xs mt-6">
      {{
        'Để mở lại ứng dụng khi hoàn toàn mất mạng, dùng bản production/PWA đã mở online ít nhất một lần.'
          | translate
      }}
    </p>
  </section>`,
  styles: [
    `
      .download-row {
        display: flex;
        align-items: center;
        gap: 16px;
        border-bottom: 1px solid #ffffff15;
        padding: 20px 0;
      }
      .download-row > div {
        flex: 1;
        min-width: 0;
      }
      .download-row h2 {
        font-size: 16px;
      }
      .download-row p,
      .download-row small {
        font-size: 12px;
        color: #aaa;
      }
      .download-row button {
        font-size: 12px;
        color: var(--sakura);
      }
      @media (max-width: 599px) {
        .download-row {
          flex-wrap: wrap;
        }
        .download-row > div {
          flex-basis: 100%;
        }
      }
    `,
  ],
})
export class OfflineComponent implements OnInit {
  error = signal('');
  constructor(public offline: OfflineService) {}
  async ngOnInit() {
    try {
      await this.offline.refresh();
    } catch {
      this.error.set('Trình duyệt không cho phép lưu offline.');
    }
  }
  async remove(key: string) {
    try {
      await this.offline.remove(key);
    } catch {
      this.error.set('Không xóa được bản tải.');
    }
  }
}
