import { Component } from '@angular/core';
@Component({
  selector: 'app-not-found',
  standalone: false,
  template: `<section class="catalog-page text-center py-20">
    <img src="/assets/not_found.svg" class="w-48 mx-auto" alt="" />
    <h1 class="text-2xl my-6">404 · {{ 'Không tìm thấy trang' | translate }}</h1>
    <p class="text-gray-400 mb-6">{{ 'Liên kết không tồn tại hoặc đã thay đổi.' | translate }}</p>
    <a routerLink="/" class="pill-button">{{ 'Trang chủ' | translate }}</a>
  </section>`,
})
export class NotFoundComponent {}
