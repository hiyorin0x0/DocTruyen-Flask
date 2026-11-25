import { Component, OnInit, OnDestroy, ChangeDetectorRef, DestroyRef } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { Router } from '@angular/router';
import { MangaService, MangaItem } from '../services/manga.service';
import { TransitionStateService } from '../shared/manga-card.component';

@Component({
  selector: 'app-home',
  templateUrl: './home.component.html',
  styleUrl: './home.component.scss',
  standalone: false,
})
export class HomeComponent implements OnInit, OnDestroy {
  mangas: MangaItem[] = [];
  sliders: MangaItem[] = [];
  hotGroups: MangaItem[][] = [];
  sliderIndex = 0;
  private intervalId: any;
  loading = true;
  openingChapter = false;
  readError = '';

  constructor(
    private destroyRef: DestroyRef,
    private mangaService: MangaService,
    private router: Router,
    public transition: TransitionStateService,
    private cdr: ChangeDetectorRef,
  ) {}

  ngOnInit(): void {
    this.loading = true;
    this.mangaService
      .getMangas()
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (data) => {
          this.mangas = data;
          this.sliders = data.slice(0, 5);
          const hot = data.slice(0, 9);
          this.hotGroups = [0, 3, 6].map((i) => hot.slice(i, i + 3)).filter((g) => g.length);
          this.loading = false;
          this.startSlider();
          this.cdr.detectChanges();
        },
        error: (err) => {
          console.error('Failed to load mangas', err);
          this.loading = false;
          this.cdr.detectChanges();
        },
      });
  }

  trackByMangaId(_index: number, item: MangaItem): string {
    return item.id;
  }

  trackByGroupIndex(index: number): number {
    return index;
  }

  ngOnDestroy(): void {
    if (this.intervalId) {
      clearInterval(this.intervalId);
    }
  }

  startSlider(): void {
    this.pauseSlider();
    this.intervalId = setInterval(() => {
      if (this.sliders.length > 0) {
        this.sliderIndex = (this.sliderIndex + 1) % this.sliders.length;
        this.cdr.detectChanges();
      }
    }, 6000);
  }

  get currentSlider(): MangaItem | null {
    return this.sliders[this.sliderIndex] || this.mangas[0] || null;
  }
  pauseSlider(): void {
    clearInterval(this.intervalId);
  }
  selectSlide(index: number): void {
    this.sliderIndex = (index + this.sliders.length) % this.sliders.length;
  }
  readFirstChapter(manga: MangaItem): void {
    this.openingChapter = true;
    this.readError = '';
    this.mangaService
      .getManga(manga.id)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (detail) => {
          const first = [...(detail.chapters || [])].sort(
            (a, b) => a.chapter_number - b.chapter_number,
          )[0];
          this.openingChapter = false;
          if (first) this.router.navigate(['/comic', manga.id, 'chap-' + first.id]);
          else this.readError = 'Truyện này chưa có chương.';
          this.cdr.detectChanges();
        },
        error: () => {
          this.openingChapter = false;
          this.readError = 'Không thể mở chương. Vui lòng thử lại.';
          this.cdr.detectChanges();
        },
      });
  }
  get recentMangas(): MangaItem[] {
    return this.mangas;
  }

  readManga(manga: MangaItem, event?: Event): void {
    if (event) event.stopPropagation();
    this.router.navigate(['/comic', manga.id]);
  }
}
