import { firstValueFrom, of } from 'rxjs';
import { OfflineService } from '../../services/offline.service';
import { Component, OnInit, OnDestroy, DestroyRef, ChangeDetectorRef } from '@angular/core';
import { switchMap, catchError } from 'rxjs/operators';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router } from '@angular/router';
import { MangaService, MangaItem, ChapterItem } from '../../services/manga.service';
import { TransitionStateService } from '../../shared/manga-card.component';

@Component({
  selector: 'app-manga-detail',
  templateUrl: './manga-detail.component.html',
  styleUrl: './manga-detail.component.scss',
  standalone: false,
})
export class MangaDetailComponent implements OnInit, OnDestroy {
  manga: MangaItem | null = null;
  loading = true;
  error: string | null = null;
  get isFollowed() {
    return this.manga ? this.mangaService.isFollowed(this.manga.id) : false;
  }
  chapterSearch = '';
  selectedChapters = new Set<string>();
  batchDownloading = false;
  downloadMessage = '';
  private cancelled = false;
  private destroyed = false;

  constructor(
    private destroyRef: DestroyRef,
    public offline: OfflineService,
    private route: ActivatedRoute,
    private router: Router,
    private mangaService: MangaService,
    private transition: TransitionStateService,
    private cdr: ChangeDetectorRef,
  ) {}

  ngOnInit(): void {
    this.route.paramMap
      .pipe(
        switchMap((params) => {
          const id = params.get('id') || '';
          this.cancelDownload();
          this.selectedChapters.clear();
          this.downloadMessage = '';
          this.error = null;
          // Mount preview manga synchronously so View Transitions morphs cover + title immediately!
          const preview = this.transition.previewManga();
          if (preview && preview.id === id) {
            this.manga = { ...preview, chapters: preview.chapters || [] };
            this.loading = false;
            this.cdr.detectChanges();
          } else {
            this.loading = true;
          }
          return this.mangaService.getManga(id).pipe(
            catchError(() => {
              if (!this.manga) this.error = 'Không thể tải thông tin truyện';
              return of(this.manga);
            }),
          );
        }),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((data) => {
        if (data) this.manga = data;
        this.loading = false;
        this.cdr.detectChanges();
      });
  }

  toggleFollow(): void {
    if (!this.manga) return;
    this.mangaService.toggleFollow(this.manga.id);
    this.cdr.detectChanges();
  }

  get filteredChapters(): ChapterItem[] {
    if (!this.manga || !this.manga.chapters) return [];
    if (!this.chapterSearch.trim()) return this.manga.chapters;
    const q = this.chapterSearch.toLowerCase().trim();
    return this.manga.chapters.filter(
      (c) => c.title.toLowerCase().includes(q) || c.chapter_number.toString().includes(q),
    );
  }

  selectChapter(id: string, selected: boolean) {
    if (selected) this.selectedChapters.add(id);
    else this.selectedChapters.delete(id);
  }
  async downloadSelected() {
    if (!this.manga || this.batchDownloading || this.offline.busy()) return;
    this.batchDownloading = true;
    this.cancelled = false;
    const manga = this.manga;
    let count = 0;
    try {
      for (const id of this.selectedChapters) {
        if (this.cancelled) break;
        this.downloadMessage = `Đang tải chương ${count + 1}/${this.selectedChapters.size}`;
        this.cdr.detectChanges();
        const chapter = await firstValueFrom(this.mangaService.getChapter(manga.id, id));
        if (this.cancelled) break;
        if (!(await this.offline.download(manga, chapter))) break;
        count++;
      }
    } catch {
      this.downloadMessage = 'Không tải được chương. Vui lòng thử lại.';
    } finally {
      this.batchDownloading = false;
      this.downloadMessage = `Đã tải ${count}/${this.selectedChapters.size} chương. ${this.offline.progress()}`;
      if (!this.destroyed) this.cdr.detectChanges();
    }
  }
  ngOnDestroy() {
    this.destroyed = true;
    this.cancelDownload();
  }
  cancelDownload() {
    this.cancelled = true;
    if (this.batchDownloading) this.offline.cancel();
  }

  get lastRead() {
    return this.manga ? this.mangaService.lastRead(this.manga.id) : undefined;
  }

  readFirstChapter(): void {
    if (this.manga && this.manga.chapters && this.manga.chapters.length > 0) {
      const firstChap = [...this.manga.chapters].sort(
        (a, b) => a.chapter_number - b.chapter_number,
      )[0];
      this.router.navigate(['/comic', this.manga.id, 'chap-' + firstChap.id]);
    }
  }

  goToChapter(chapterId: string): void {
    if (!this.manga) return;
    this.router.navigate(['/comic', this.manga.id, 'chap-' + chapterId]);
  }
}
