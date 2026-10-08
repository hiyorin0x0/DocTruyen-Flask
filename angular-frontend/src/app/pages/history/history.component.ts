import { Component, OnInit } from '@angular/core';
import { MangaService, HistoryItem } from '../../services/manga.service';

@Component({
  selector: 'app-history',
  template: `
    <div class="max-w-6xl mx-auto px-4 sm:px-6 py-8">
      <app-library-nav></app-library-nav>
      <h1 class="text-2xl font-bold text-white mb-6 flex items-center gap-2">
        <svg class="w-6 h-6 text-sakura" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
        {{ 'Lịch sử đọc truyện' | translate }}
      </h1>

      <div *ngIf="mangaService.history().length === 0" class="text-center py-20 text-gray-400">
        <img src="/assets/not_found.svg" class="w-48 mx-auto mb-4 opacity-50" alt="Empty" />
        <p class="text-lg mb-2">{{ 'Chưa có lịch sử đọc truyện nào' | translate }}</p>
        <p class="text-sm text-gray-500 mb-6">
          {{ 'Những chương truyện bạn đọc sẽ tự động xuất hiện ở đây.' | translate }}
        </p>
        <button routerLink="/" class="px-6 py-2 bg-sakura text-white rounded-full text-sm">
          {{ 'Bắt đầu đọc truyện' | translate }}
        </button>
      </div>

      <div *ngIf="mangaService.history().length > 0" class="space-y-3">
        <div
          *ngFor="let item of mangaService.history()"
          [routerLink]="['/comic', item.mangaId, 'chap-' + item.chapterId]"
          class="bg-dark-card hover:bg-white/5 border border-white/5 rounded-2xl p-4 flex items-center gap-4 cursor-pointer transition-colors group"
        >
          <img
            [src]="item.coverUrl"
            class="w-16 h-20 object-cover rounded-xl flex-shrink-0"
            [alt]="item.mangaTitle"
          />
          <div class="flex-1 truncate">
            <h3
              class="text-base font-semibold text-white truncate group-hover:text-sakura transition-colors"
            >
              {{ item.mangaTitle }}
            </h3>
            <p class="text-sm text-sakura mt-1">
              {{ 'Đang đọc:' | translate }} {{ item.chapterTitle }}
            </p>
            <p class="text-xs text-gray-500 mt-1">
              {{ 'Lần đọc gần nhất:' | translate }} {{ item.readAt | date: 'dd/MM/yyyy HH:mm' }}
            </p>
          </div>
          <button
            (click)="
              $event.stopPropagation();
              $event.preventDefault();
              mangaService.removeHistory(item.mangaId)
            "
            class="text-gray-400 text-xs"
          >
            {{ 'Xóa' | translate }}
          </button>
          <button
            class="px-4 py-2 bg-sakura/10 hover:bg-sakura text-sakura hover:text-white rounded-xl text-xs font-semibold transition-colors flex items-center gap-1"
          >
            {{ 'Đọc tiếp' | translate
            }}<svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M9 5l7 7-7 7"
              />
            </svg>
          </button>
        </div>
      </div>
    </div>
  `,
  standalone: false,
})
export class HistoryComponent {
  constructor(public mangaService: MangaService) {}
}
