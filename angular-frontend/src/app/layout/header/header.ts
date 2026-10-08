import { NotificationService, Notice } from '../../services/notification.service';
import {
  Component,
  EventEmitter,
  Output,
  OnInit,
  ChangeDetectorRef,
  ViewChild,
  ElementRef,
  HostListener,
  DestroyRef,
} from '@angular/core';
import { Subject, of } from 'rxjs';
import { debounceTime, switchMap, catchError } from 'rxjs/operators';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { Router } from '@angular/router';
import { MangaService, MangaItem } from '../../services/manga.service';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-header',
  templateUrl: './header.html',
  standalone: false,
})
export class Header implements OnInit {
  @Output() toggleMenu = new EventEmitter<void>();
  @ViewChild('mobileInput') mobileInputRef?: ElementRef<HTMLInputElement>;

  private searchInput = new Subject<string>();
  searchQuery = '';
  searchResults: MangaItem[] = [];
  isSearchFocused = false;
  isMobileSearchOpen = false;
  showNotifications = false;

  get notifications() {
    return this.notices.items();
  }
  openNotice(notice: Notice) {
    this.notices.markRead([notice.id]);
    this.showNotifications = false;
    this.router.navigate(['/comic', notice.manga_id, 'chap-' + notice.id]);
  }

  constructor(
    public notices: NotificationService,
    private destroyRef: DestroyRef,
    private router: Router,
    private mangaService: MangaService,
    public authService: AuthService,
    private cdr: ChangeDetectorRef,
  ) {}

  ngOnInit(): void {
    this.searchInput
      .pipe(
        debounceTime(180),
        switchMap((query) =>
          query.trim()
            ? this.mangaService.searchMangas(query).pipe(catchError(() => of([])))
            : of([]),
        ),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe((results) => {
        this.searchResults = results.slice(0, 6);
        this.cdr.detectChanges();
      });
  }
  @HostListener('document:keydown.escape') dismissOverlays(): void {
    this.showNotifications = false;
    this.isSearchFocused = false;
    this.closeMobileSearch();
  }

  onToggleMenu(): void {
    this.toggleMenu.emit();
  }

  openMobileSearch(): void {
    this.isMobileSearchOpen = true;
    this.cdr.detectChanges();
    setTimeout(() => {
      if (this.destroyRef.destroyed) return;
      this.mobileInputRef?.nativeElement?.focus();
    }, 100);
  }

  closeMobileSearch(): void {
    this.isMobileSearchOpen = false;
    this.searchQuery = '';
    this.searchInput.next('');
    this.searchResults = [];
    this.cdr.detectChanges();
  }

  onSearchInput(): void {
    this.searchInput.next(this.searchQuery);
  }

  submitSearch(): void {
    if (this.searchQuery.trim()) {
      const q = this.searchQuery.trim();
      this.isSearchFocused = false;
      this.isMobileSearchOpen = false;
      this.router.navigate(['/search'], { queryParams: { q } });
      this.cdr.detectChanges();
    }
  }

  selectManga(id: string): void {
    this.isSearchFocused = false;
    this.isMobileSearchOpen = false;
    this.searchQuery = '';
    this.router.navigate(['/comic', id]);
    this.cdr.detectChanges();
  }

  onSearchBlur(): void {
    setTimeout(() => {
      if (this.destroyRef.destroyed) return;
      this.isSearchFocused = false;
      this.cdr.detectChanges();
    }, 200);
  }

  toggleNotifications(): void {
    this.showNotifications = !this.showNotifications;
    if (this.showNotifications) this.notices.refresh();
    this.cdr.detectChanges();
  }

  markAllAsRead(): void {
    this.notices.markRead(this.notifications.filter((n) => !n.read).map((n) => n.id));
    this.cdr.detectChanges();
  }

  get unreadCount(): number {
    return this.notifications.filter((n) => !n.read).length;
  }
}
