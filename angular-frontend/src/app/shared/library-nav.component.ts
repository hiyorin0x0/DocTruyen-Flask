import { Component } from '@angular/core';
import { MangaService } from '../services/manga.service';
@Component({
  selector: 'app-library-nav',
  standalone: false,
  template: `<nav class="library-nav">
      <a routerLink="/follow" routerLinkActive="active">{{ 'Yêu thích' | translate }}</a
      ><a routerLink="/history" routerLinkActive="active">{{ 'Lịch sử' | translate }}</a
      ><a routerLink="/offline" routerLinkActive="active">{{ 'Đã tải xuống' | translate }}</a>
    </nav>
    <p class="text-xs text-gray-400 mb-5" role="status">
      {{ library.syncMessage() | translate }}
    </p>`,
  styles: [
    `
      .library-nav {
        display: flex;
        gap: 20px;
        border-bottom: 1px solid #ffffff15;
        margin-bottom: 12px;
      }
      .library-nav a {
        padding: 12px 0;
        font-size: 14px;
      }
      .library-nav .active {
        color: var(--sakura);
        border-bottom: 2px solid var(--sakura);
      }
    `,
  ],
})
export class LibraryNavComponent {
  constructor(public library: MangaService) {}
}
