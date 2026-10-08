import { TestBed } from '@angular/core/testing';
import { of, throwError } from 'rxjs';
import { AdminComponent } from './admin.component';
import { AdminService, CmsChapter, CmsManga } from './admin.service';
import { AuthService } from '../../services/auth.service';

describe('CMS editing workflow', () => {
  const manga: CmsManga = {
    id: 'm',
    title: 'Manga',
    author: '',
    description: '',
    genres: '',
    status: 'Đang tiến hành',
    cover_image_url: '/cover',
    published: false,
    archived: false,
    version: 1,
    chapter_count: 1,
    chapters: [],
  };
  const chapter: CmsChapter = {
    id: 'c',
    manga_id: 'm',
    title: 'One',
    chapter_number: 1,
    published: false,
    archived: false,
    version: 2,
    page_count: 2,
    images: [
      { id: 'p1', image_url: '/1' },
      { id: 'p2', image_url: '/2' },
    ],
  };
  async function setup() {
    const api = {
      get: vi.fn((path: string) =>
        of(path === '/mangas/m' ? manga : { data: [], total: 0, pages: 0 }),
      ),
      put: vi.fn(() => of({ ...chapter, version: 3 })),
      post: vi.fn(),
      upload: vi.fn(),
    };
    TestBed.configureTestingModule({
      imports: [AdminComponent],
      providers: [
        { provide: AdminService, useValue: api },
        { provide: AuthService, useValue: { currentUser: { role: 'admin' } } },
      ],
    });
    TestBed.overrideComponent(AdminComponent, { set: { template: '' } });
    const fixture = TestBed.createComponent(AdminComponent),
      editor = fixture.componentInstance;
    fixture.detectChanges();
    await fixture.whenStable();
    editor.tab.set('catalog');
    editor.fillManga(manga);
    editor.chapter.set(chapter);
    editor.chapterTitle = chapter.title;
    editor.chapterNumber = chapter.chapter_number;
    editor.images.set(chapter.images || []);
    return { fixture, editor, api };
  }
  it('keeps original page ids when reordering and sends the editing version', async () => {
    const { editor, api } = await setup();
    editor.movePage(1, -1);
    editor.saveChapter();
    await vi.waitFor(() => expect(editor.busy()).toBe(false));
    expect(api.put).toHaveBeenCalledWith(
      '/chapters/c',
      expect.objectContaining({
        version: 2,
        images: [
          { id: 'p2', image_url: '/2' },
          { id: 'p1', image_url: '/1' },
        ],
      }),
    );
  });
  it('preserves edits after a conflict and asks before switching away', async () => {
    const { editor, api } = await setup();
    editor.form.title = 'Unsaved title';
    editor.switchTab('overview');
    expect(editor.tab()).toBe('catalog');
    expect(editor.pendingDiscard()).not.toBeNull();
    editor.pendingDiscard.set(null);
    api.put.mockReturnValue(
      throwError(() => ({ error: { message: 'Content changed elsewhere' } })),
    );
    editor.saveChapter();
    await vi.waitFor(() => expect(editor.busy()).toBe(false));
    expect(editor.error()).toBe('Content changed elsewhere');
    expect(editor.form.title).toBe('Unsaved title');
  });
  it('sorts upload filenames numerically before appending new pages', async () => {
    const { editor, api } = await setup();
    api.upload.mockReturnValue(
      of({ data: [{ url: '/new1' }, { url: '/new2' }, { url: '/new10' }] }),
    );
    const input = {
      files: [
        new File([''], 'page10.png'),
        new File([''], 'page2.png'),
        new File([''], 'page1.png'),
      ],
      value: 'selected',
    };
    editor.uploadPages({ target: input } as unknown as Event);
    await vi.waitFor(() => expect(editor.busy()).toBe(false));
    expect(api.upload.mock.calls[0][0].map((f: File) => f.name)).toEqual([
      'page1.png',
      'page2.png',
      'page10.png',
    ]);
    expect(editor.images().map((p) => p.image_url)).toEqual([
      '/1',
      '/2',
      '/new1',
      '/new2',
      '/new10',
    ]);
  });
});
