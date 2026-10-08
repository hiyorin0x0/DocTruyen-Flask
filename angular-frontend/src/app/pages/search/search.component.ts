import { Component, OnInit, ChangeDetectorRef, DestroyRef } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { of } from 'rxjs';
import { switchMap, catchError } from 'rxjs/operators';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MangaService, MangaItem } from '../../services/manga.service';

@Component({
  selector: 'app-search',
  template: `
    <div class="catalog-page">
      <h1 class="text-2xl font-bold text-white mb-2">{{ 'Kết quả tìm kiếm' | translate }}</h1>
      <form (ngSubmit)="submit()" class="flex gap-3 my-4">
        <input
          [attr.aria-label]="'Từ khóa tìm kiếm' | translate"
          name="query"
          [(ngModel)]="draft"
          [placeholder]="'Tên truyện hoặc tác giả' | translate"
          class="flex-1 min-w-0 rounded-full border border-gray-700 bg-dark-card px-4 py-2"
        /><button class="pill-button">{{ 'Tìm kiếm' | translate }}</button>
      </form>
      <p *ngIf="error" role="alert">{{ error | translate }}</p>
      <p class="text-sm text-gray-400 mb-6" *ngIf="query">
        {{ 'Từ khóa:' | translate }} <span class="text-sakura font-medium">"{{ query }}"</span> ({{
          results.length
        }}
        {{ 'kết quả)' | translate }}
      </p>

      <div *ngIf="loading" class="flex justify-center py-20">
        <div class="animate-spin rounded-full h-10 w-10 border-t-2 border-sakura"></div>
      </div>

      <div
        *ngIf="query && !loading && !error && results.length === 0"
        class="text-center py-20 text-gray-400"
      >
        <img src="/assets/not_found.svg" class="w-48 mx-auto mb-4 opacity-50" alt="Not found" />
        <p class="text-lg mb-2">{{ 'Không tìm thấy truyện phù hợp' | translate }}</p>
        <p class="text-sm text-gray-500">
          {{ 'Thử tìm kiếm với tên truyện khác hoặc tên tác giả.' | translate }}
        </p>
      </div>

      <div *ngIf="!loading && results.length > 0" class="manga-grid">
        <app-manga-card *ngFor="let m of visibleResults" [manga]="m"></app-manga-card>
      </div>
      <nav
        *ngIf="totalPages > 1"
        [attr.aria-label]="'Phân trang' | translate"
        class="flex justify-center gap-6 my-8"
      >
        <button [disabled]="page <= 1" (click)="setPage(page - 1)">
          {{ 'Trang trước' | translate }}</button
        ><span>{{ page }} / {{ totalPages }}</span
        ><button [disabled]="page >= totalPages" (click)="setPage(page + 1)">Trang sau</button>
      </nav>
      <app-trending *ngIf="!query"></app-trending>
    </div>
  `,
  standalone: false,
})
export class SearchComponent implements OnInit {
  page = 1;
  get totalPages() {
    return Math.ceil(this.results.length / 24);
  }
  get visibleResults() {
    return this.results.slice((this.page - 1) * 24, this.page * 24);
  }
  setPage(page: number) {
    this.router.navigate(['/search'], { queryParams: { q: this.query, page } });
  }
  query = '';
  draft = '';
  error = '';
  results: MangaItem[] = [];
  loading = false;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private destroyRef: DestroyRef,
    private cdr: ChangeDetectorRef,
    private mangaService: MangaService,
  ) {}

  submit(): void {
    this.router.navigate(['/search'], { queryParams: { q: this.draft.trim() } });
  }
  ngOnInit(): void {
    this.route.queryParams
      .pipe(
        switchMap((params) => {
          this.query = String(params['q'] || params['query'] || '').trim();
          this.page = Math.max(1, Number(params['page']) || 1);
          this.draft = this.query;
          this.error = '';
          this.loading = !!this.query;
          return this.query
            ? this.mangaService.searchMangas(this.query).pipe(
                catchError(() => {
                  this.error = 'Không tải được kết quả. Vui lòng thử lại.';
                  return of([]);
                }),
              )
            : of([]);
        }),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((data) => {
        this.results = data;
        this.loading = false;
        this.cdr.detectChanges();
      });
  }
}
