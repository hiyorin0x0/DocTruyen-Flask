import { Component } from '@angular/core';
@Component({
  selector: 'app-about',
  standalone: false,
  template: `<article class="catalog-page max-w-3xl">
    <img src="/assets/app_icon.png" alt="Raiku" width="72" />
    <h1 class="text-3xl text-sakura my-4">Raiku</h1>
    <p class="my-4">
      {{
        'Ứng dụng đọc truyện mã nguồn mở. Phiên bản Angular sử dụng thư viện tập trung trên Flask và SQLite.'
          | translate
      }}
    </p>
    <p class="my-4 text-gray-400">
      {{
        'Truyện và hình ảnh trong bộ seed hiện tại phục vụ kiểm thử. Nội dung được quản lý bởi máy chủ thư viện.'
          | translate
      }}
    </p>
    <a
      class="text-sakura"
      href="https://github.com/manga-raiku/raiku-app"
      target="_blank"
      rel="noopener"
      >{{ 'Mã nguồn dự án Vue gốc ↗' | translate }}</a
    >
    <div class="mt-6">
      <a routerLink="/settings">{{ '‹ Cài đặt' | translate }}</a>
    </div>
  </article>`,
})
export class AboutComponent {}
