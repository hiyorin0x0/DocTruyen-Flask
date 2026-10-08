import { Component, DestroyRef, HostListener, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { TranslationModule } from '../../shared/translation-module';
import { AuthService } from '../../services/auth.service';
import {
  AdminService,
  CmsManga,
  CmsChapter,
  CmsPage,
  CmsList,
  CmsUser,
  CmsComment,
  CmsAudit,
  CmsDashboard,
} from './admin.service';
@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, TranslationModule],
  templateUrl: './admin.component.html',
  styleUrls: ['./admin.component.scss', './admin-editor.scss'],
})
export class AdminComponent {
  api = inject(AdminService);
  auth = inject(AuthService);
  destroy = inject(DestroyRef);
  tab = signal('overview');
  busy = signal(false);
  error = signal('');
  message = signal('');
  dashboard = signal<CmsDashboard | null>(null);
  rows = signal<CmsManga[]>([]);
  users = signal<CmsUser[]>([]);
  comments = signal<CmsComment[]>([]);
  audit = signal<CmsAudit[]>([]);
  total = signal(0);
  pages = signal(0);
  page = signal(1);
  manga = signal<CmsManga | null>(null);
  chapter = signal<CmsChapter | null>(null);
  images = signal<CmsPage[]>([]);
  pendingArchive = signal<'manga' | 'chapter' | null>(null);
  pendingRole = signal<{ user: CmsUser; role: string } | null>(null);
  pendingDiscard = signal<(() => void) | null>(null);
  private discardAllowed = false;
  @HostListener('window:beforeunload', ['$event'])
  protectUnsaved(event: BeforeUnloadEvent) {
    if (this.busy() || this.hasUnsavedChanges()) {
      event.preventDefault();
      event.returnValue = '';
    }
  }
  private allowSwitch(action: () => void) {
    if (this.busy()) return false;
    if (!this.discardAllowed && this.hasUnsavedChanges()) {
      this.pendingDiscard.set(action);
      return false;
    }
    return true;
  }
  discardChanges() {
    const action = this.pendingDiscard();
    this.pendingDiscard.set(null);
    this.discardAllowed = true;
    try {
      action?.();
    } finally {
      this.discardAllowed = false;
    }
  }
  q = '';
  state = 'all';
  newTitle = '';
  chapterTitle = '';
  chapterNumber = 1;
  newChapterTitle = '';
  newChapterNumber = 1;
  form = {
    title: '',
    author: '',
    description: '',
    genres: '',
    status: 'Đang tiến hành',
    cover_image_url: '',
  };
  ngOnInit() {
    this.run(async () => {
      this.dashboard.set(await firstValueFrom(this.api.get<CmsDashboard>('/dashboard')));
    });
  }
  async run(action: () => Promise<void>) {
    if (this.busy()) return;
    this.busy.set(true);
    this.error.set('');
    this.message.set('');
    try {
      await action();
    } catch (e: any) {
      if (!this.destroy.destroyed)
        this.error.set(
          e?.error?.message || e?.error?.msg || 'Không thể thực hiện. Vui lòng thử lại.',
        );
    } finally {
      if (!this.destroy.destroyed) this.busy.set(false);
    }
  }
  async load() {
    const query = '?page=' + this.page() + '&q=' + encodeURIComponent(this.q);
    let result: CmsList<any>;
    if (this.tab() === 'catalog') {
      result = await firstValueFrom(
        this.api.get<CmsList<CmsManga>>('/mangas' + query + '&state=' + this.state),
      );
      this.rows.set(result.data);
    } else if (this.tab() === 'users') {
      result = await firstValueFrom(this.api.get<CmsList<CmsUser>>('/users' + query));
      this.users.set(result.data);
    } else if (this.tab() === 'comments') {
      result = await firstValueFrom(this.api.get<CmsList<CmsComment>>('/comments' + query));
      this.comments.set(result.data);
    } else if (this.tab() === 'audit') {
      result = await firstValueFrom(this.api.get<CmsList<CmsAudit>>('/audit' + query));
      this.audit.set(result.data);
    } else {
      this.dashboard.set(await firstValueFrom(this.api.get<CmsDashboard>('/dashboard')));
      return;
    }
    this.total.set(result.total);
    this.pages.set(result.pages);
  }
  switchTab(tab: string) {
    if (!this.allowSwitch(() => this.switchTab(tab))) return;
    this.run(async () => {
      this.tab.set(tab);
      this.q = '';
      this.page.set(1);
      this.manga.set(null);
      this.chapter.set(null);
      this.pendingArchive.set(null);
      await this.load();
    });
  }
  search() {
    this.run(async () => {
      this.page.set(1);
      await this.load();
    });
  }
  paginate(delta: number) {
    this.run(async () => {
      this.page.update((p) => p + delta);
      await this.load();
    });
  }
  fillManga(m: CmsManga) {
    this.manga.set(m);
    this.form = {
      title: m.title,
      author: m.author,
      description: m.description,
      genres: m.genres,
      status: m.status,
      cover_image_url: m.cover_image_url,
    };
  }
  openManga(id: string) {
    if (!this.allowSwitch(() => this.openManga(id))) return;
    this.run(async () => {
      const m = await firstValueFrom(this.api.get<CmsManga>('/mangas/' + id));
      this.fillManga(m);
      this.chapter.set(null);
      this.newChapterNumber = Math.max(0, ...(m.chapters || []).map((c) => c.chapter_number)) + 1;
    });
  }
  createManga() {
    if (!this.allowSwitch(() => this.createManga())) return;
    this.run(async () => {
      const m = await firstValueFrom(this.api.post<CmsManga>('/mangas', { title: this.newTitle }));
      this.fillManga(m);
      this.newTitle = '';
      this.chapter.set(null);
      await this.load();
      this.message.set('Đã tạo truyện nháp. Thêm ảnh bìa và chương trước khi xuất bản.');
    });
  }
  saveManga(extra: Partial<CmsManga> = {}) {
    const m = this.manga();
    if (!m) return;
    this.run(async () => {
      const value = { ...this.form, version: m.version, ...extra };
      if (!value.cover_image_url) delete (value as any).cover_image_url;
      this.fillManga(await firstValueFrom(this.api.put<CmsManga>('/mangas/' + m.id, value)));
      this.pendingArchive.set(null);
      await this.load();
      this.message.set('Đã lưu truyện.');
    });
  }
  uploadCover(event: Event) {
    const input = event.target as HTMLInputElement;
    const files = Array.from(input.files || []);
    if (!files.length) return;
    this.run(async () => {
      const r = await firstValueFrom(this.api.upload([files[0]]));
      this.form.cover_image_url = r.data[0].url;
      this.message.set('Ảnh bìa đã tải lên. Bấm Lưu thay đổi để gắn vào truyện.');
    });
    input.value = '';
  }
  createChapter() {
    if (!this.allowSwitch(() => this.createChapter())) return;
    const m = this.manga();
    if (!m) return;
    this.run(async () => {
      const c = await firstValueFrom(
        this.api.post<CmsChapter>('/mangas/' + m.id + '/chapters', {
          title: this.newChapterTitle,
          chapter_number: this.newChapterNumber,
        }),
      );
      this.chapter.set(c);
      this.images.set([]);
      this.chapterTitle = c.title;
      this.chapterNumber = c.chapter_number;
      this.newChapterTitle = '';
      this.newChapterNumber += 1;
      await this.reloadManga();
      this.message.set('Đã tạo chương nháp. Tải ảnh và lưu trước khi xuất bản.');
    });
  }
  openChapter(id: string) {
    if (!this.allowSwitch(() => this.openChapter(id))) return;
    this.run(async () => {
      const c = await firstValueFrom(this.api.get<CmsChapter>('/chapters/' + id));
      this.chapter.set(c);
      this.images.set(c.images || []);
      this.chapterTitle = c.title;
      this.chapterNumber = c.chapter_number;
      this.pendingArchive.set(null);
    });
  }
  async reloadManga() {
    const m = this.manga();
    if (m) this.manga.set(await firstValueFrom(this.api.get<CmsManga>('/mangas/' + m.id)));
    await this.load();
  }
  saveChapter(extra: Partial<CmsChapter> = {}) {
    const c = this.chapter();
    if (!c) return;
    this.run(async () => {
      const result = await firstValueFrom(
        this.api.put<CmsChapter>('/chapters/' + c.id, {
          title: this.chapterTitle || c.title,
          chapter_number: this.chapterNumber,
          images: this.images().map((p) => ({ id: p.id, image_url: p.image_url })),
          version: c.version,
          ...extra,
        }),
      );
      this.chapter.set(result);
      this.images.set(result.images || []);
      this.pendingArchive.set(null);
      await this.reloadManga();
      this.message.set('Đã lưu chương và thứ tự trang.');
    });
  }
  uploadPages(event: Event) {
    const input = event.target as HTMLInputElement;
    const files = Array.from(input.files || []).sort((a, b) =>
      a.name.localeCompare(b.name, undefined, { numeric: true }),
    );
    if (!files.length) return;
    this.run(async () => {
      let uploaded = 0;
      for (let i = 0; i < files.length; i += 10) {
        this.message.set(
          'Đang tải ảnh ' + (i + 1) + '–' + Math.min(i + 10, files.length) + ' / ' + files.length,
        );
        const r = await firstValueFrom(this.api.upload(files.slice(i, i + 10)));
        this.images.update((old) => [...old, ...r.data.map((a) => ({ image_url: a.url }))]);
        uploaded += r.data.length;
      }
      this.message.set('Đã tải ' + uploaded + ' ảnh lên server. Bấm Lưu chương để gắn các trang.');
    });
    input.value = '';
  }
  movePage(index: number, delta: number) {
    if (this.busy()) return;
    const next = index + delta;
    if (next < 0 || next >= this.images().length) return;
    this.images.update((old) => {
      const a = [...old];
      [a[index], a[next]] = [a[next], a[index]];
      return a;
    });
  }
  removePage(index: number) {
    if (!this.busy()) this.images.update((old) => old.filter((_, i) => i !== index));
  }
  archive() {
    if (this.pendingArchive() === 'manga') this.saveManga({ archived: true });
    else this.saveChapter({ archived: true });
  }
  moderate(c: CmsComment) {
    this.run(async () => {
      await firstValueFrom(this.api.put('/comments/' + c.id, { hidden: !c.hidden }));
      await this.load();
      this.message.set('Đã cập nhật kiểm duyệt bình luận.');
    });
  }
  applyRole() {
    const change = this.pendingRole();
    if (!change) return;
    this.run(async () => {
      await firstValueFrom(
        this.api.put('/users/' + change.user.id + '/role', { role: change.role }),
      );
      this.pendingRole.set(null);
      await this.load();
      this.message.set('Đã cập nhật quyền tài khoản.');
    });
  }
  hasUnsavedChanges() {
    const m = this.manga();
    const c = this.chapter();
    return (
      !!m &&
      (Object.entries(this.form).some(([key, v]) => v !== (m as any)[key]) ||
        (!!c &&
          (this.chapterTitle !== c.title ||
            this.chapterNumber !== c.chapter_number ||
            JSON.stringify(this.images().map((p) => p.image_url)) !==
              JSON.stringify((c.images || []).map((p) => p.image_url)))))
    );
  }
  auditLabel(action: string) {
    return (
      (
        {
          'manga.create': 'Thêm truyện',
          'manga.update': 'Cập nhật truyện',
          'chapter.create': 'Thêm chương',
          'chapter.update': 'Cập nhật chương',
          'media.upload': 'Tải ảnh lên',
          'role.reader': 'Chuyển thành độc giả',
          'role.editor': 'Cấp quyền biên tập',
          'role.admin': 'Cấp quyền quản trị',
          'comment.hide': 'Ẩn bình luận',
          'comment.restore': 'Hiện lại bình luận',
        } as Record<string, string>
      )[action] || action
    );
  }
}
