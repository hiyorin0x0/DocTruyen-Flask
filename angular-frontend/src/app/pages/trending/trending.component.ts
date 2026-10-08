import { HttpClient } from '@angular/common/http';
import { switchMap, map } from 'rxjs/operators';
import { API } from '../../services/api';
import { Component, ChangeDetectorRef, DestroyRef, OnInit } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { MangaService, MangaItem } from '../../services/manga.service';
@Component({
  selector: 'app-trending',
  standalone: false,
  template: ` <section class="catalog-page trending-page">
    <h1>
      <img appImageFallback src="/assets/trending_fire_1.png" alt="" />{{
        'Thịnh hành' | translate
      }}
    </h1>
    <nav class="flex gap-4 mb-6">
      <button *ngFor="let p of periods" [class.text-sakura]="period === p.id" (click)="load(p.id)">
        {{ p.label | translate }}
      </button>
    </nav>
    <div class="trending-panel">
      <h2>
        <img appImageFallback src="/assets/trending-card__icon-left.svg" alt="" />{{
          'Truyện nổi bật' | translate
        }}<img appImageFallback src="/assets/trending-card__icon-right.svg" alt="" />
      </h2>
      <p class="text-center text-gray-400 text-xs mb-6">
        {{ 'Xếp hạng theo lượt đọc chương, mỗi người được tính một lần/chương/ngày.' | translate }}
      </p>
      <div *ngIf="loading" class="page-state" role="status">
        {{ 'Đang tải truyện…' | translate }}
      </div>
      <p *ngIf="error" role="alert">{{ error | translate }}</p>
      <div class="trending-list">
        <a *ngFor="let manga of mangas" [routerLink]="['/comic', manga.id]"
          ><img appImageFallback [src]="manga.cover_image_url" [alt]="manga.title" loading="lazy" />
          <div>
            <h3>{{ manga.title }}</h3>
            <p>{{ views[manga.id] || 0 }} {{ 'lượt đọc' | translate }}</p>
            <p>{{ manga.author }}</p>
            <small>{{ manga.status }}</small>
            <p class="line-clamp-2">{{ manga.description }}</p>
            <p class="text-sakura">{{ manga.genres }}</p>
          </div></a
        >
      </div>
      <p *ngIf="!loading && !mangas.length" class="page-state">
        {{ 'Chưa có lượt đọc trong khoảng thời gian này.' | translate }}
      </p>
    </div>
  </section>`,
  styles: [
    `
      .trending-page > h1 {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 32px;
        font-style: italic;
        margin-bottom: 24px;
      }
      .trending-page > h1 img {
        width: 36px;
      }
      .trending-panel {
        background: linear-gradient(#f27fb510, transparent 260px);
        border-radius: 14px;
        padding: 24px;
      }
      .trending-panel h2 {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 12px;
        color: #f8c1d5;
        margin-bottom: 12px;
      }
      .trending-panel h2 img {
        width: 35px;
      }
      .trending-list {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 28px;
      }
      .trending-list > a {
        display: flex;
        gap: 16px;
        min-width: 0;
      }
      .trending-list > a > img {
        width: 120px;
        aspect-ratio: 190/247;
        object-fit: cover;
        border-radius: 8px;
        align-self: flex-start;
      }
      .trending-list h3 {
        font-size: 18px;
        margin-bottom: 8px;
      }
      .trending-list p,
      .trending-list small {
        color: #aaa;
        font-size: 12px;
        margin: 8px 0;
      }
      .trending-list a:hover h3 {
        color: var(--sakura);
      }
      @media (max-width: 599px) {
        .trending-panel {
          padding: 16px 0;
        }
        .trending-list {
          grid-template-columns: 1fr;
        }
        .trending-page > h1 {
          font-size: 26px;
        }
      }
    `,
  ],
})
export class TrendingComponent implements OnInit {
  mangas: MangaItem[] = [];
  views: Record<string, number> = {};
  period = 'week';
  periods = [
    { id: 'day', label: 'Hôm nay' },
    { id: 'week', label: 'Tuần' },
    { id: 'month', label: 'Tháng' },
    { id: 'all', label: 'Tất cả' },
  ];
  error = '';
  loading = true;
  constructor(
    private http: HttpClient,
    private service: MangaService,
    private cdr: ChangeDetectorRef,
    private destroyRef: DestroyRef,
  ) {}
  ngOnInit() {
    this.load('week');
  }
  load(period: string) {
    this.period = period;
    this.loading = true;
    this.error = '';
    this.http
      .get<{ data: { manga_id: string; views: number }[] }>(API + '/trending?period=' + period)
      .pipe(
        switchMap((rank) =>
          this.service.getMangas().pipe(map((all) => ({ rank: rank.data, all }))),
        ),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe({
        next: ({ rank, all }) => {
          if (this.period !== period) return;
          this.views = Object.fromEntries(rank.map((r) => [r.manga_id, r.views]));
          this.mangas = rank
            .map((r) => all.find((m) => m.id === r.manga_id))
            .filter((m): m is MangaItem => !!m);
          this.loading = false;
          this.cdr.detectChanges();
        },
        error: () => {
          this.error = 'Không tải được xếp hạng';
          this.loading = false;
          this.cdr.detectChanges();
        },
      });
  }
}
