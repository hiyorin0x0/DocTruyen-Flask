import {
  Component,
  OnInit,
  OnDestroy,
  ChangeDetectorRef,
  DestroyRef,
  HostListener,
} from '@angular/core';
import { forkJoin, of, from } from 'rxjs';
import { switchMap, catchError } from 'rxjs/operators';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router } from '@angular/router';
import { MangaService, MangaItem, ChapterDetail, ChapterItem } from '../../services/manga.service';
import { SettingsService } from '../../services/settings.service';
import { OfflineService } from '../../services/offline.service';
@Component({
  selector: 'app-reader',
  templateUrl: './reader.component.html',
  styleUrl: './reader.component.scss',
  standalone: false,
})
export class ReaderComponent implements OnInit, OnDestroy {
  mangaId = '';
  chapterId = '';
  manga: MangaItem | null = null;
  chapter: ChapterDetail | null = null;
  loading = true;
  error: string | null = null;
  page = 0;
  showSettings = false;
  showTools = true;
  autoScroll = false;
  imageErrors = new Set<number>();
  restoreTarget: number | null = null;
  private loadedPages = new Set<number>();
  private saveTimer?: ReturnType<typeof setTimeout>;
  private scrollTimer?: ReturnType<typeof setInterval>;
  private touchX = 0;
  private touchY = 0;
  constructor(
    private destroyRef: DestroyRef,
    private route: ActivatedRoute,
    private router: Router,
    public mangaService: MangaService,
    private cdr: ChangeDetectorRef,
    public settings: SettingsService,
    public offline: OfflineService,
  ) {}
  ngOnInit() {
    this.route.paramMap
      .pipe(
        switchMap((params) => {
          this.saveProgress();
          this.releaseImages();
          this.mangaId = params.get('id') || '';
          this.chapterId = (params.get('chapId') || '').replace(/^chap-/, '');
          this.loading = true;
          this.error = null;
          this.chapter = null;
          this.page = 0;
          this.imageErrors.clear();
          this.loadedPages.clear();
          this.restoreTarget = null;
          const local = this.route.snapshot?.queryParamMap.get('offline') === '1';
          return forkJoin({
            manga: local
              ? from(this.offline.manga(this.mangaId))
              : this.mangaService.getManga(this.mangaId),
            chapter: local
              ? from(this.offline.chapter(this.mangaId, this.chapterId))
              : this.mangaService.getChapter(this.mangaId, this.chapterId),
          }).pipe(
            catchError(() => {
              this.loading = false;
              this.error =
                'Không tải được chương. Nếu mất mạng, hãy mở chương đã tải trong thư viện offline.';
              this.cdr.detectChanges();
              return of(null);
            }),
          );
        }),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((result) => {
        if (!result) return;
        const { manga, chapter } = result;
        this.manga = {
          ...manga,
          chapters: [...(manga.chapters || [])].sort((a, b) => a.chapter_number - b.chapter_number),
        };
        this.chapter = chapter;
        this.loading = false;
        const previous = this.mangaService.lastRead(manga.id);
        this.page =
          previous?.chapterId === chapter.id
            ? Math.min(previous.page || 0, Math.max(0, chapter.images.length - 1))
            : 0;
        if (this.settings.value().mode === 'vertical' && this.page > 0)
          this.restoreTarget = this.page;
        this.mangaService.recordRead(manga.id, chapter.id);
        this.saveProgress();
        this.cdr.detectChanges();
        requestAnimationFrame(() => {
          if (this.destroyRef.destroyed) return;
          if (this.restoreTarget !== null) this.restoreProgress();
          else window.scrollTo({ top: 0 });
        });
      });
  }
  imageLoaded(index: number) {
    this.loadedPages.add(index);
    this.restoreProgress();
  }
  imageFailed(index: number) {
    this.imageErrors.add(index);
    this.loadedPages.add(index);
    this.restoreProgress();
  }
  private restoreProgress() {
    const target = this.restoreTarget;
    if (target === null) return;
    const completed = Array.from(
      { length: target + 1 },
      (_, i) =>
        this.loadedPages.has(i) ||
        document.querySelector<HTMLImageElement>('#reader-page-' + i + ' img')?.complete,
    ).every(Boolean);
    if (completed) {
      requestAnimationFrame(() => {
        if (this.destroyRef.destroyed || this.restoreTarget !== target) return;
        this.scrollToPage();
        this.restoreTarget = null;
      });
    }
  }
  get pages() {
    return this.chapter?.images || [];
  }
  get spread() {
    return this.pages.slice(
      this.page,
      this.page + (this.settings.value().mode === 'double' ? 2 : 1),
    );
  }
  get prevChapter(): ChapterItem | null {
    const list = this.manga?.chapters || [];
    const i = list.findIndex((c) => c.id === this.chapter?.id);
    return list[i - 1] || null;
  }
  get nextChapter(): ChapterItem | null {
    const list = this.manga?.chapters || [];
    const i = list.findIndex((c) => c.id === this.chapter?.id);
    return i >= 0 ? list[i + 1] || null : null;
  }
  goToChapter(id: string) {
    this.router.navigate(['/comic', this.mangaId, 'chap-' + id], {
      queryParamsHandling: 'preserve',
    });
  }
  onChapterChange(event: Event) {
    this.goToChapter((event.target as HTMLSelectElement).value);
  }
  setPage(page: number) {
    if (!Number.isFinite(page) || !this.pages.length) return;
    this.restoreTarget = null;
    this.page = Math.max(0, Math.min(this.pages.length - 1, Math.floor(page)));
    if (this.settings.value().mode === 'vertical') this.scrollToPage();
    this.scheduleSave();
  }
  movePage(delta: number) {
    const step = this.settings.value().mode === 'double' ? 2 : 1;
    const next = this.page + delta * step;
    if (next >= this.pages.length) {
      if (this.settings.value().autoNext && this.nextChapter) this.goToChapter(this.nextChapter.id);
      return;
    }
    this.setPage(next);
  }
  scrollToPage() {
    document.getElementById('reader-page-' + this.page)?.scrollIntoView({ block: 'start' });
  }
  scrollToTop() {
    this.setPage(0);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
  modeChanged(mode: 'vertical' | 'single' | 'double') {
    this.settings.update({ mode });
    this.stopAutoScroll();
    this.cdr.detectChanges();
    if (mode === 'vertical') requestAnimationFrame(() => this.scrollToPage());
  }
  scheduleSave() {
    clearTimeout(this.saveTimer);
    this.saveTimer = setTimeout(() => this.saveProgress(), 500);
  }
  saveProgress() {
    clearTimeout(this.saveTimer);
    if (!this.manga || !this.chapter) return;
    this.mangaService.saveHistory({
      mangaId: this.manga.id,
      mangaTitle: this.manga.title,
      coverUrl: this.manga.cover_image_url,
      chapterId: this.chapter.id,
      chapterTitle: this.chapter.title || 'Chương ' + this.chapter.chapter_number,
      readAt: new Date().toISOString(),
      page: this.page,
    });
  }
  @HostListener('window:scroll') onScroll() {
    if (this.settings.value().mode !== 'vertical' || this.loading || this.restoreTarget !== null)
      return;
    const images = Array.from(document.querySelectorAll<HTMLElement>('[data-reader-page]'));
    const candidate = images.find((el) => el.getBoundingClientRect().bottom > 120);
    if (candidate) {
      const page = Number(candidate.dataset['readerPage']);
      if (page !== this.page) {
        this.page = page;
        this.scheduleSave();
      }
    }
  }
  @HostListener('document:visibilitychange') onVisibility() {
    if (document.hidden) {
      this.saveProgress();
      this.stopAutoScroll();
    }
  }
  @HostListener('document:keydown', ['$event']) onKey(e: KeyboardEvent) {
    if (
      (e.target as HTMLElement)?.closest('input,select,textarea,button') ||
      e.ctrlKey ||
      e.metaKey ||
      e.altKey
    )
      return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      e.preventDefault();
      this.movePage(
        (e.key === 'ArrowRight' ? 1 : -1) * (this.settings.value().direction === 'rtl' ? -1 : 1),
      );
    }
    if (e.key === 'Escape') {
      this.showSettings = false;
      this.showTools = true;
      this.stopAutoScroll();
    }
  }
  touchStart(e: TouchEvent) {
    this.touchX = e.changedTouches[0].clientX;
    this.touchY = e.changedTouches[0].clientY;
  }
  touchEnd(e: TouchEvent) {
    if (this.settings.value().mode === 'vertical') return;
    const x = e.changedTouches[0].clientX - this.touchX;
    const y = e.changedTouches[0].clientY - this.touchY;
    if (Math.abs(x) > 60 && Math.abs(x) > Math.abs(y))
      this.movePage((x < 0 ? 1 : -1) * (this.settings.value().direction === 'rtl' ? -1 : 1));
  }
  toggleAutoScroll() {
    if (this.autoScroll) {
      this.stopAutoScroll();
      return;
    }
    this.autoScroll = true;
    this.scrollTimer = setInterval(() => {
      window.scrollBy(0, 2);
      if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) {
        this.stopAutoScroll();
        if (this.settings.value().autoNext && this.nextChapter)
          this.goToChapter(this.nextChapter.id);
      }
    }, 30);
  }
  stopAutoScroll() {
    clearInterval(this.scrollTimer);
    this.autoScroll = false;
  }
  async fullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch {
      this.error = 'Trình duyệt không hỗ trợ toàn màn hình.';
    }
    this.cdr.detectChanges();
  }
  retryImage(img: HTMLImageElement, index: number) {
    this.imageErrors.delete(index);
    img.src = this.pages[index].image_url;
  }
  private releaseImages() {
    this.chapter?.images.forEach((im) => {
      if (im.image_url.startsWith('blob:')) URL.revokeObjectURL(im.image_url);
    });
  }
  ngOnDestroy() {
    this.saveProgress();
    this.stopAutoScroll();
    this.releaseImages();
  }
}
