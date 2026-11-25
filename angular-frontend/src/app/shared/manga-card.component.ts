import { Component, Injectable, Input, inject, signal } from '@angular/core';
import { MangaItem } from '../services/manga.service';

@Injectable({ providedIn: 'root' })
export class TransitionStateService {
  readonly previewManga = signal<MangaItem | null>(null);

  prepareTransition(manga: MangaItem, event?: Event): void {
    this.previewManga.set(manga);
    if (typeof document === 'undefined') return;
    // Clear any stale view-transition-name on other cards before snapshot
    document
      .querySelectorAll<HTMLElement>('[data-vt-active="1"]')
      .forEach((el) => {
        el.style.viewTransitionName = '';
        el.removeAttribute('data-vt-active');
      });

    const target = event?.currentTarget as HTMLElement | null;
    if (!target) return;
    const img = target.querySelector<HTMLElement>('img');
    const title = target.querySelector<HTMLElement>('h3, h1');
    const meta = target.querySelector<HTMLElement>('.hot-info p, .cover-bottom, .hero-author');

    if (img) {
      img.style.viewTransitionName = 'manga-hero-cover';
      img.setAttribute('data-vt-active', '1');
    }
    if (title) {
      title.style.viewTransitionName = 'manga-hero-title';
      title.setAttribute('data-vt-active', '1');
    }
    if (meta) {
      meta.style.viewTransitionName = 'manga-hero-meta';
      meta.setAttribute('data-vt-active', '1');
    }
  }
}

@Component({
  selector: 'app-manga-card',
  standalone: false,
  template: `<a
    class="manga-card"
    [routerLink]="['/comic', manga.id]"
    (click)="transition.prepareTransition(manga, $event)"
    ><div class="manga-cover">
      <img
        appImageFallback
        [src]="manga.cover_image_url"
        [alt]="manga.title"
        loading="lazy"
        referrerpolicy="no-referrer"
      /><span class="cover-label">{{ manga.status }}</span>
      <div class="cover-bottom">
        <ng-container *ngIf="manga.latest_chapter as chapter; else author"
          >{{ 'Chương' | translate }} {{ chapter.chapter_number
          }}<small class="block">{{ chapter.created_at | date: 'dd/MM/yyyy' }}</small></ng-container
        ><ng-template #author>{{ manga.author }}</ng-template>
      </div>
    </div>
    <h3>{{ manga.title }}</h3></a
  >`,
})
export class MangaCardComponent {
  readonly transition = inject(TransitionStateService);
  @Input({ required: true }) manga!: MangaItem;
}
