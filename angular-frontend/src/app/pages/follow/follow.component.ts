import { combineLatest } from 'rxjs';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { Component, OnInit, ChangeDetectorRef, DestroyRef } from '@angular/core';
import { MangaService, MangaItem } from '../../services/manga.service';

@Component({
  selector: 'app-follow',
  template: `
    <div class="catalog-page">
      <app-library-nav></app-library-nav>
      <p *ngIf="error" role="alert">{{ error | translate }}</p>
      <h1 class="text-2xl font-bold text-white mb-6 flex items-center gap-2">
        <svg class="w-6 h-6 text-sakura" fill="currentColor" viewBox="0 0 24 24">
          <path
            d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"
          />
        </svg>
        {{ 'Truyện yêu thích (Theo dõi)' | translate }}
      </h1>

      <div *ngIf="loading" class="flex justify-center py-20">
        <div class="animate-spin rounded-full h-10 w-10 border-t-2 border-sakura"></div>
      </div>

      <div *ngIf="!loading && followedMangas.length === 0" class="text-center py-20 text-gray-400">
        <img src="/assets/not_found.svg" class="w-48 mx-auto mb-4 opacity-50" alt="Empty" />
        <p class="text-lg mb-2">{{ 'Bạn chưa theo dõi truyện nào' | translate }}</p>
        <p class="text-sm text-gray-500 mb-6">
          {{ 'Hãy bấm "Theo dõi" ở trang chi tiết truyện để lưu lại đây.' | translate }}
        </p>
        <button routerLink="/" class="px-6 py-2 bg-sakura text-white rounded-full text-sm">
          {{ 'Khám phá truyện ngay' | translate }}
        </button>
      </div>

      <div *ngIf="!loading && followedMangas.length > 0" class="manga-grid">
        <app-manga-card *ngFor="let m of followedMangas" [manga]="m"></app-manga-card>
      </div>
    </div>
  `,
  standalone: false,
})
export class FollowComponent implements OnInit {
  followedMangas: MangaItem[] = [];
  loading = true;
  error = '';

  constructor(
    private destroyRef: DestroyRef,
    private mangaService: MangaService,
    private cdr: ChangeDetectorRef,
  ) {}

  ngOnInit(): void {
    combineLatest([this.mangaService.getMangas(), this.mangaService.follows$])
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: ([all, ids]) => {
          this.followedMangas = all.filter((m) => ids.includes(m.id));
          this.loading = false;
          this.cdr.detectChanges();
        },
        error: () => {
          this.loading = false;
          this.error = 'Không tải được thư viện. Vui lòng kiểm tra kết nối.';
          this.cdr.detectChanges();
        },
      });
  }
}
