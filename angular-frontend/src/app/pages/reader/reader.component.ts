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
import { ThemeService } from '../../services/theme.service';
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

  // 3D Interactive Book Page-Flip State
  flipDir: 'next' | 'prev' | null = null;
  flipProgress = 0;
  flipAnimating = false;
  private isDragging = false;
  private dragStartX = 0;
  private dragStartY = 0;
  private dragMoved = false;
  private activePointerId: number | null = null;
  private flipTimer?: ReturnType<typeof setTimeout>;

  constructor(
    private destroyRef: DestroyRef,
    private route: ActivatedRoute,
    private router: Router,
    public mangaService: MangaService,
    private cdr: ChangeDetectorRef,
    public settings: SettingsService,
    public offline: OfflineService,
    public theme: ThemeService,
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
    const mode = this.settings.value().mode;
    if (mode !== 'vertical' && delta !== 0 && !this.flipAnimating) {
      this.triggerAnimatedFlip(delta > 0 ? 'next' : 'prev');
      return;
    }
    this.commitPageDelta(delta);
  }

  private commitPageDelta(delta: number) {
    const step = this.settings.value().mode === 'double' ? 2 : 1;
    const next = this.page + delta * step;
    if (next >= this.pages.length) {
      if (this.settings.value().autoNext && this.nextChapter) this.goToChapter(this.nextChapter.id);
      return;
    }
    this.setPage(next);
  }

  get isPagedMode(): boolean {
    return this.settings.value().mode !== 'vertical';
  }

  get isDoubleMode(): boolean {
    return this.settings.value().mode === 'double';
  }

  get isRtl(): boolean {
    return this.settings.value().direction === 'rtl';
  }

  private canTurn(dir: 'next' | 'prev'): boolean {
    const step = this.isDoubleMode ? 2 : 1;
    if (dir === 'prev') return this.page > 0;
    if (this.page + step < this.pages.length) return true;
    return !!(this.settings.value().autoNext && this.nextChapter);
  }

  private pageAt(idx: number) {
    return idx >= 0 && idx < this.pages.length ? this.pages[idx] : null;
  }

  // ---- Single-page book helpers (fixed spine on left in LTR, right in RTL) ----
  get singleUnderPage() {
    if (this.flipDir === 'next') return this.pageAt(this.page + 1);
    return this.pageAt(this.page);
  }

  get singleLeafPage() {
    if (this.flipDir === 'next') return this.pageAt(this.page);
    if (this.flipDir === 'prev') return this.pageAt(this.page - 1);
    return null;
  }

  get singleLeafTransform(): string {
    if (!this.flipDir) return 'rotateY(0deg)';
    const sign = this.isRtl ? 1 : -1;
    const p = this.flipDir === 'next' ? this.flipProgress : 1 - this.flipProgress;
    const angle = sign * 180 * p;
    const curl = Math.sin(p * Math.PI);
    const skew = sign * -2.2 * curl;
    const lift = 18 * curl;
    return `translateZ(${lift}px) rotateY(${angle}deg) skewY(${skew}deg)`;
  }

  // ---- Double-page open-book helpers (center spine, only 1 half turns) ----
  get doubleTurningSide(): 'left' | 'right' | null {
    if (!this.flipDir) return null;
    if (!this.isRtl) return this.flipDir === 'next' ? 'right' : 'left';
    return this.flipDir === 'next' ? 'left' : 'right';
  }

  private spreadPair(baseIndex: number) {
    const first = this.pageAt(baseIndex);
    const second = this.pageAt(baseIndex + 1);
    return this.isRtl ? { left: second, right: first } : { left: first, right: second };
  }

  get doubleLeftBase() {
    const cur = this.spreadPair(this.page);
    if (this.doubleTurningSide === 'left') {
      const targetBase = this.page + (this.flipDir === 'next' ? 2 : -2);
      return this.spreadPair(targetBase).left;
    }
    return cur.left;
  }

  get doubleRightBase() {
    const cur = this.spreadPair(this.page);
    if (this.doubleTurningSide === 'right') {
      const targetBase = this.page + (this.flipDir === 'next' ? 2 : -2);
      return this.spreadPair(targetBase).right;
    }
    return cur.right;
  }

  get doubleLeafFront() {
    const cur = this.spreadPair(this.page);
    if (this.doubleTurningSide === 'right') return cur.right;
    if (this.doubleTurningSide === 'left') return cur.left;
    return null;
  }

  get doubleLeafBack() {
    if (!this.flipDir) return null;
    const targetBase = this.page + (this.flipDir === 'next' ? 2 : -2);
    const target = this.spreadPair(targetBase);
    if (this.doubleTurningSide === 'right') return target.left;
    if (this.doubleTurningSide === 'left') return target.right;
    return null;
  }

  get doubleLeafTransform(): string {
    const side = this.doubleTurningSide;
    if (!side) return 'rotateY(0deg)';
    const sign = side === 'right' ? -1 : 1;
    const angle = sign * 180 * this.flipProgress;
    const curl = Math.sin(this.flipProgress * Math.PI);
    const skew = sign * -2.4 * curl;
    const lift = 22 * curl;
    return `translateZ(${lift}px) rotateY(${angle}deg) skewY(${skew}deg)`;
  }

  get flipShadowOpacity(): number {
    return Math.sin(this.flipProgress * Math.PI) * 0.65;
  }

  onBookPointerDown(e: PointerEvent) {
    if (!this.isPagedMode || this.flipAnimating) return;
    if ((e.target as HTMLElement)?.closest('button, a, select, input')) return;
    this.isDragging = true;
    this.dragMoved = false;
    this.dragStartX = e.clientX;
    this.dragStartY = e.clientY;
    this.activePointerId = e.pointerId;
    (e.currentTarget as HTMLElement)?.setPointerCapture?.(e.pointerId);
  }

  onBookPointerMove(e: PointerEvent) {
    if (!this.isDragging || e.pointerId !== this.activePointerId) return;
    const dx = e.clientX - this.dragStartX;
    const dy = e.clientY - this.dragStartY;
    if (!this.dragMoved && Math.abs(dx) < 8 && Math.abs(dy) < 8) return;
    if (!this.dragMoved && Math.abs(dy) > Math.abs(dx) * 1.4) {
      this.isDragging = false;
      return;
    }
    this.dragMoved = true;
    const dir: 'next' | 'prev' = (dx < 0 ? 1 : -1) * (this.isRtl ? -1 : 1) > 0 ? 'next' : 'prev';
    if (!this.canTurn(dir)) {
      this.flipDir = null;
      this.flipProgress = 0;
      this.cdr.detectChanges();
      return;
    }
    this.flipDir = dir;
    this.flipAnimating = false;
    const span = Math.max(220, window.innerWidth * (this.isDoubleMode ? 0.48 : 0.6));
    this.flipProgress = Math.min(1, Math.max(0.01, Math.abs(dx) / span));
    this.cdr.detectChanges();
  }

  onBookPointerUp(e: PointerEvent) {
    if (!this.isDragging || e.pointerId !== this.activePointerId) return;
    this.isDragging = false;
    this.activePointerId = null;

    if (!this.dragMoved) {
      const ratio = e.clientX / Math.max(1, window.innerWidth);
      if (ratio < 0.25) {
        this.triggerAnimatedFlip(this.isRtl ? 'next' : 'prev');
      } else if (ratio > 0.75) {
        this.triggerAnimatedFlip(this.isRtl ? 'prev' : 'next');
      } else {
        this.showTools = !this.showTools;
        if (!this.showTools) this.showSettings = false;
        this.cdr.detectChanges();
      }
      return;
    }

    if (!this.flipDir) return;
    const dir = this.flipDir;
    const shouldCommit = this.flipProgress >= 0.22;
    this.finishFlip(dir, shouldCommit);
  }

  onBookPointerCancel() {
    if (!this.isDragging) return;
    this.isDragging = false;
    this.activePointerId = null;
    if (this.flipDir) this.finishFlip(this.flipDir, false);
  }

  triggerAnimatedFlip(dir: 'next' | 'prev') {
    if (!this.canTurn(dir) || this.flipAnimating) return;
    const step = this.isDoubleMode ? 2 : 1;
    if (dir === 'next' && this.page + step >= this.pages.length) {
      this.commitPageDelta(1);
      return;
    }
    this.flipDir = dir;
    this.flipAnimating = false;
    this.flipProgress = 0.01;
    this.cdr.detectChanges();
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        if (this.destroyRef.destroyed) return;
        this.finishFlip(dir, true);
      });
    });
  }

  private finishFlip(dir: 'next' | 'prev', commit: boolean) {
    clearTimeout(this.flipTimer);
    this.flipAnimating = true;
    this.flipProgress = commit ? 1 : 0;
    this.cdr.detectChanges();
    this.flipTimer = setTimeout(() => {
      if (this.destroyRef.destroyed) return;
      if (commit) this.commitPageDelta(dir === 'next' ? 1 : -1);
      this.flipAnimating = false;
      this.flipDir = null;
      this.flipProgress = 0;
      this.cdr.detectChanges();
    }, 620);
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
    clearTimeout(this.flipTimer);
    this.saveProgress();
    this.stopAutoScroll();
    this.releaseImages();
  }
}
