import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, Router, convertToParamMap } from '@angular/router';
import { BehaviorSubject, of } from 'rxjs';
import { GenreComponent } from './genre.component';
import { MangaService } from '../../services/manga.service';

describe('Catalog filters', () => {
  it('combines exact genre and status filters with chapter sorting and pagination', () => {
    const params = new BehaviorSubject(
      convertToParamMap({ g: 'Hành Động', status: 'Đang tiến hành', sort: 'chapter', page: '2' }),
    );
    const data = Array.from({ length: 50 }, (_, i) => ({
      id: String(i),
      title: 'Manga ' + i,
      genres: i < 31 ? 'Hành Động, Giả Tưởng' : 'Hành Động Nâng Cao',
      status: 'Đang tiến hành',
      latest_chapter: { chapter_number: i + 1 },
    }));
    TestBed.configureTestingModule({
      declarations: [GenreComponent],
      providers: [
        { provide: ActivatedRoute, useValue: { queryParamMap: params } },
        { provide: Router, useValue: { navigate: vi.fn() } },
        { provide: MangaService, useValue: { getMangas: () => of(data) } },
      ],
    });
    TestBed.overrideComponent(GenreComponent, { set: { template: '' } });
    const fixture = TestBed.createComponent(GenreComponent);
    fixture.detectChanges();
    const catalog = fixture.componentInstance;
    expect(catalog.filteredMangas).toHaveLength(31);
    expect(catalog.totalPages).toBe(2);
    expect(catalog.visibleMangas).toHaveLength(7);
    expect(catalog.visibleMangas[0].latest_chapter?.chapter_number).toBe(7);
    params.next(convertToParamMap({ g: 'Hành Động', status: 'Hoàn thành' }));
    expect(catalog.filteredMangas).toHaveLength(0);
  });
});
