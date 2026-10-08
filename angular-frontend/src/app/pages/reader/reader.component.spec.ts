import { signal } from '@angular/core';
import { SettingsService } from '../../services/settings.service';
import { OfflineService } from '../../services/offline.service';
import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';
import { Subject, of } from 'rxjs';
import { ReaderComponent } from './reader.component';
import { MangaService } from '../../services/manga.service';
describe('Reader data coordination', () => {
  it('keeps the saved page until earlier images finish loading', () => {
    vi.stubGlobal('requestAnimationFrame', (callback: FrameRequestCallback) => {
      callback(0);
      return 1;
    });
    const service = {
      getManga: () => of({ id: 'm', title: 'Manga', chapters: [] }),
      getChapter: () =>
        of({
          id: 'c',
          images: [{ image_url: '/1.png' }, { image_url: '/2.png' }, { image_url: '/3.png' }],
        }),
      lastRead: () => ({ chapterId: 'c', page: 2 }),
      recordRead: vi.fn(),
      saveHistory: vi.fn(),
    };
    TestBed.configureTestingModule({
      declarations: [ReaderComponent],
      providers: [
        provideRouter([]),
        { provide: SettingsService, useValue: { value: signal({ mode: 'vertical' }) } },
        { provide: OfflineService, useValue: {} },
        { provide: MangaService, useValue: service },
        {
          provide: ActivatedRoute,
          useValue: { paramMap: of(convertToParamMap({ id: 'm', chapId: 'chap-c' })) },
        },
      ],
    });
    TestBed.overrideComponent(ReaderComponent, { set: { template: '' } });
    const fixture = TestBed.createComponent(ReaderComponent);
    const first = document.createElement('div');
    first.dataset['readerPage'] = '0';
    first.getBoundingClientRect = () => ({ bottom: 300 }) as DOMRect;
    document.body.appendChild(first);
    try {
      fixture.detectChanges();
      const reader = fixture.componentInstance;
      expect(reader.restoreTarget).toBe(2);
      reader.onScroll();
      expect(reader.page).toBe(2);
      reader.imageLoaded(0);
      reader.imageLoaded(1);
      expect(reader.restoreTarget).toBe(2);
      const restore = vi.spyOn(reader, 'scrollToPage');
      reader.imageLoaded(2);
      expect(restore).toHaveBeenCalled();
      expect(reader.restoreTarget).toBeNull();
    } finally {
      first.remove();
      fixture.destroy();
      vi.unstubAllGlobals();
    }
  });
  it('opens downloaded chapters without requesting chapter data from the API', async () => {
    const manga = {
      id: 'm',
      title: 'Downloaded',
      cover_image_url: '/cover.png',
      chapters: [{ id: 'c', chapter_number: 1 }],
    };
    const chapter = {
      id: 'c',
      chapter_number: 1,
      title: 'Cached',
      images: [{ image_url: '/cached.png', page_number: 1 }],
    };
    const api = {
      getManga: vi.fn(),
      getChapter: vi.fn(),
      saveHistory: vi.fn(),
      lastRead: () => ({ chapterId: 'c', page: 0 }),
      recordRead: vi.fn(),
    };
    const offline = { manga: vi.fn(async () => manga), chapter: vi.fn(async () => chapter) };
    TestBed.configureTestingModule({
      declarations: [ReaderComponent],
      providers: [
        provideRouter([]),
        { provide: SettingsService, useValue: { value: signal({ mode: 'single' }) } },
        { provide: OfflineService, useValue: offline },
        { provide: MangaService, useValue: api },
        {
          provide: ActivatedRoute,
          useValue: {
            paramMap: of(convertToParamMap({ id: 'm', chapId: 'chap-c' })),
            snapshot: { queryParamMap: convertToParamMap({ offline: '1' }) },
          },
        },
      ],
    });
    TestBed.overrideComponent(ReaderComponent, { set: { template: '' } });
    const fixture = TestBed.createComponent(ReaderComponent);
    fixture.detectChanges();
    await fixture.whenStable();
    expect(offline.chapter).toHaveBeenCalledWith('m', 'c');
    expect(api.getChapter).not.toHaveBeenCalled();
    expect(api.getManga).not.toHaveBeenCalled();
    expect(fixture.componentInstance.chapter?.title).toBe('Cached');
    fixture.componentInstance.setPage(NaN);
    expect(fixture.componentInstance.page).toBe(0);
  });
  it('waits for manga metadata before saving history and sorts chapter navigation', () => {
    const manga$ = new Subject<any>();
    const chapter$ = new Subject<any>();
    const service = {
      getManga: vi.fn(() => manga$),
      getChapter: vi.fn(() => chapter$),
      saveHistory: vi.fn(),
      lastRead: vi.fn(() => undefined),
      recordRead: vi.fn(),
    };
    TestBed.configureTestingModule({
      declarations: [ReaderComponent],
      providers: [
        provideRouter([]),
        {
          provide: SettingsService,
          useValue: { value: signal({ mode: 'vertical', direction: 'ltr' }) },
        },
        { provide: OfflineService, useValue: {} },
        {
          provide: ActivatedRoute,
          useValue: { paramMap: of(convertToParamMap({ id: 'm', chapId: 'chap-c1' })) },
        },
        { provide: MangaService, useValue: service },
      ],
    });
    TestBed.overrideComponent(ReaderComponent, { set: { template: '' } });
    const fixture = TestBed.createComponent(ReaderComponent);
    fixture.detectChanges();
    chapter$.next({ id: 'c1', title: 'First', chapter_number: 1, images: [] });
    chapter$.complete();
    expect(service.saveHistory).not.toHaveBeenCalled();
    manga$.next({
      id: 'm',
      title: 'Manga',
      cover_image_url: '/cover.png',
      chapters: [
        { id: 'c2', chapter_number: 2 },
        { id: 'c1', chapter_number: 1 },
      ],
    });
    manga$.complete();
    expect(service.saveHistory).toHaveBeenCalledWith(
      expect.objectContaining({ mangaId: 'm', chapterId: 'c1', mangaTitle: 'Manga' }),
    );
    expect(fixture.componentInstance.prevChapter).toBeNull();
    expect(fixture.componentInstance.nextChapter?.id).toBe('c2');
  });
});
