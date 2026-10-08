import { Component, OnInit, ChangeDetectorRef, DestroyRef } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MangaService, MangaItem } from '../../services/manga.service';

@Component({
  selector: 'app-genre',
  template: `
    <div class="catalog-page">
      <div class="flex items-center justify-between mb-6">
        <div>
          <h1 class="text-2xl font-bold text-white flex items-center gap-2">
            <span class="w-2 h-6 bg-sakura rounded-full inline-block"></span>
            {{ 'Thể loại truyện' | translate }}
          </h1>
          <p class="text-xs sm:text-sm text-gray-400 mt-1">
            {{ 'Khám phá các bộ truyện tranh theo thể loại yêu thích của bạn' | translate }}
          </p>
        </div>
        <span
          *ngIf="!loading"
          class="text-xs text-gray-400 bg-white/5 px-3 py-1.5 rounded-full border border-white/5"
        >
          {{ filteredMangas.length }} {{ 'truyện' | translate }}
        </span>
      </div>

      <!-- Genre Pills -->
      <div class="flex flex-wrap gap-2 mb-8">
        <button
          (click)="selectGenre('Tất cả')"
          [class]="
            selectedGenre === 'Tất cả'
              ? 'bg-sakura text-white shadow-lg'
              : 'bg-white/5 text-gray-300 hover:bg-white/10 hover:text-white'
          "
          class="px-4 py-2 rounded-xl text-xs sm:text-sm font-medium transition-all cursor-pointer border border-transparent hover:border-white/10"
        >
          {{ 'Tất cả' | translate }}
        </button>
        <button
          *ngFor="let g of allGenres"
          (click)="selectGenre(g)"
          [class]="
            selectedGenre === g
              ? 'bg-sakura text-white shadow-lg'
              : 'bg-white/5 text-gray-300 hover:bg-white/10 hover:text-white'
          "
          class="px-4 py-2 rounded-xl text-xs sm:text-sm font-medium transition-all cursor-pointer border border-transparent hover:border-white/10"
        >
          {{ g | translate }}
        </button>
      </div>

      <div class="flex flex-wrap gap-4 mb-6">
        <label
          >{{ 'Trạng thái' | translate }}
          <select
            class="bg-dark-card rounded-lg p-2"
            [ngModel]="status"
            (ngModelChange)="filters({ status: $event, page: 1 })"
          >
            <option value="">{{ 'Tất cả' | translate }}</option>
            <option *ngFor="let state of statuses" [value]="state">{{ state | translate }}</option>
          </select></label
        ><label
          >{{ 'Sắp xếp' | translate }}
          <select
            class="bg-dark-card rounded-lg p-2"
            [ngModel]="sort"
            (ngModelChange)="filters({ sort: $event, page: 1 })"
          >
            <option value="updated">{{ 'Mới cập nhật' | translate }}</option>
            <option value="title">{{ 'Tên truyện' | translate }}</option>
            <option value="chapter">{{ 'Số chương' | translate }}</option>
          </select></label
        >
      </div>
      <p *ngIf="error" role="alert">{{ error | translate }}</p>
      <!-- Loading State -->
      <div *ngIf="loading" class="flex justify-center py-24">
        <div class="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-sakura"></div>
      </div>

      <!-- Empty State -->
      <div *ngIf="!loading && filteredMangas.length === 0" class="text-center py-20 text-gray-400">
        <img src="/assets/not_found.svg" class="w-40 mx-auto mb-4 opacity-50" alt="Not found" />
        <p class="text-base mb-1">
          {{ 'Chưa có truyện nào thuộc thể loại "' | translate }}{{ selectedGenre }}"
        </p>
        <p class="text-xs text-gray-500 mb-4">
          {{ 'Hãy chọn thể loại khác để khám phá thêm.' | translate }}
        </p>
        <button
          (click)="selectGenre('Tất cả')"
          class="px-5 py-2 bg-sakura text-white rounded-full text-xs font-medium"
        >
          {{ 'Xem tất cả thể loại' | translate }}
        </button>
      </div>

      <!-- Manga Grid -->
      <div *ngIf="!loading && filteredMangas.length > 0" class="manga-grid">
        <app-manga-card *ngFor="let m of visibleMangas" [manga]="m"></app-manga-card>
      </div>
      <nav
        *ngIf="totalPages > 1"
        [attr.aria-label]="'Phân trang' | translate"
        class="flex justify-center gap-6 my-8"
      >
        <button [disabled]="page <= 1" (click)="filters({ page: page - 1 })">
          {{ 'Trang trước' | translate }}</button
        ><span>{{ page }}/{{ totalPages }}</span
        ><button [disabled]="page >= totalPages" (click)="filters({ page: page + 1 })">
          Trang sau
        </button>
      </nav>
    </div>
  `,
  standalone: false,
})
export class GenreComponent implements OnInit {
  page = 1;
  status = '';
  sort = 'updated';
  error = '';
  mangas: MangaItem[] = [];
  allGenres: string[] = [
    'Hành Động',
    'Phiêu Lưu',
    'Hài Hước',
    'Siêu Nhiên',
    'Học Đường',
    'Lãng Mạn',
    'Giả Tưởng',
    'Drama',
    'Điệp Viên',
    'Gia Đình',
  ];
  selectedGenre = 'Tất cả';
  loading = true;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private destroyRef: DestroyRef,
    private mangaService: MangaService,
    private cdr: ChangeDetectorRef,
  ) {}

  ngOnInit(): void {
    this.route.queryParamMap.pipe(takeUntilDestroyed(this.destroyRef)).subscribe((params) => {
      this.selectedGenre = params.get('g') || 'Tất cả';
      this.status = params.get('status') || '';
      this.sort = params.get('sort') || 'updated';
      this.page = Math.max(1, Number(params.get('page')) || 1);
      this.cdr.detectChanges();
    });
    this.mangaService
      .getMangas()
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (data) => {
          this.mangas = data;
          this.allGenres = [
            ...new Set(
              data.flatMap((m) =>
                m.genres
                  .split(',')
                  .map((g) => g.trim())
                  .filter(Boolean),
              ),
            ),
          ];
          this.loading = false;
          this.cdr.detectChanges();
        },
        error: () => {
          this.error = 'Không tải được danh sách truyện.';
          this.loading = false;
          this.cdr.detectChanges();
        },
      });
  }

  selectGenre(g: string): void {
    this.filters({ g: g === 'Tất cả' ? null : g, page: 1 });
  }

  filters(value: Record<string, unknown>) {
    this.router.navigate(['/genre'], { queryParams: value, queryParamsHandling: 'merge' });
  }
  get filteredMangas(): MangaItem[] {
    const list = this.mangas.filter(
      (m) =>
        (this.selectedGenre === 'Tất cả' ||
          (m.genres || '')
            .split(',')
            .some((g) => g.trim().toLowerCase() === this.selectedGenre.toLowerCase())) &&
        (!this.status || m.status === this.status),
    );
    if (this.sort === 'title') list.sort((a, b) => a.title.localeCompare(b.title));
    if (this.sort === 'chapter')
      list.sort(
        (a, b) => (b.latest_chapter?.chapter_number || 0) - (a.latest_chapter?.chapter_number || 0),
      );
    return list;
  }
  get statuses() {
    return [...new Set(this.mangas.map((m) => m.status))];
  }
  get totalPages() {
    return Math.ceil(this.filteredMangas.length / 24);
  }
  get visibleMangas() {
    return this.filteredMangas.slice((this.page - 1) * 24, this.page * 24);
  }
}
