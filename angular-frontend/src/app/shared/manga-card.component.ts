import { Component, Input } from '@angular/core';
import { MangaItem } from '../services/manga.service';
@Component({
  selector: 'app-manga-card',
  standalone: false,
  template: `<a class="manga-card" [routerLink]="['/comic', manga.id]"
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
  @Input({ required: true }) manga!: MangaItem;
}
