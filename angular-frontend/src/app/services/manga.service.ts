import { Injectable, signal } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, BehaviorSubject, of, from, firstValueFrom } from 'rxjs';
import { map, catchError } from 'rxjs/operators';
import { AuthService } from './auth.service';
import { OfflineService } from './offline.service';
import { API } from './api';
export interface MangaItem {
  id: string;
  title: string;
  description: string;
  author: string;
  cover_image_url: string;
  genres: string;
  status: string;
  chapters?: ChapterItem[];
  latest_chapter?: ChapterItem | null;
  updated_at?: string;
}

export interface ChapterItem {
  id: string;
  title: string;
  chapter_number: number;
  created_at?: string;
}

export interface ChapterDetail {
  id: string;
  manga_id: string;
  title: string;
  chapter_number: number;
  images: { id: string; image_url: string; page_number: number }[];
}

export interface HistoryItem {
  mangaId: string;
  mangaTitle: string;
  coverUrl: string;
  chapterId: string;
  chapterTitle: string;
  readAt: string;
  page?: number;
}

interface Operation {
  id: string;
  type: 'follow' | 'history' | 'remove';
  mangaId: string;
  value: any;
}
@Injectable({ providedIn: 'root' })
export class MangaService {
  followed = signal<string[]>([]);
  history = signal<HistoryItem[]>([]);
  private owner = 'guest';
  private syncing = false;
  private followsSubject = new BehaviorSubject<string[]>([]);
  follows$ = this.followsSubject.asObservable();
  private historySubject = new BehaviorSubject<HistoryItem[]>([]);
  history$ = this.historySubject.asObservable();
  syncMessage = signal('');
  constructor(
    private http: HttpClient,
    private auth: AuthService,
    private offline: OfflineService,
  ) {
    this.followsSubject.subscribe((v) => this.followed.set(v));
    this.historySubject.subscribe((v) => this.history.set(v));
    this.auth.currentUser$.subscribe((user) => {
      const owner = user?.id || 'guest';
      this.owner = owner;
      this.followsSubject.next(this.read('follows', []));
      this.historySubject.next(this.read('history', []));
      this.sync();
    });
    window.addEventListener('online', () => this.sync());
  }
  private key(name: string) {
    return this.owner === 'guest' ? 'raiku_' + name : 'raiku_' + this.owner + '_' + name;
  }
  private read<T>(name: string, fallback: T): T {
    try {
      return JSON.parse(localStorage.getItem(this.key(name)) || 'null') ?? fallback;
    } catch {
      return fallback;
    }
  }
  private persist(name: string, value: any) {
    localStorage.setItem(this.key(name), JSON.stringify(value));
  }
  private queue(type: Operation['type'], mangaId: string, value: any) {
    if (this.owner === 'guest') return;
    const ops = this.read<Operation[]>('pending', []).filter(
      (op) => !(op.mangaId === mangaId && op.type === type),
    );
    ops.push({ id: crypto.randomUUID(), type, mangaId, value });
    this.persist('pending', ops);
    void this.sync();
  }
  async sync() {
    if (this.owner === 'guest' || this.syncing || !navigator.onLine) return;
    const owner = this.owner;
    const headers = this.auth.headers;
    this.syncing = true;
    let succeeded = false;
    this.syncMessage.set('Đang đồng bộ…');
    try {
      let operations = this.read<Operation[]>('pending', []);
      while (operations.length && this.owner === owner) {
        const op = operations[0];
        const url =
          API + '/library/' + (op.type === 'follow' ? 'follow' : 'history') + '/' + op.mangaId;
        await firstValueFrom(
          op.type === 'remove'
            ? this.http.delete(url, { headers })
            : this.http.put(url, op.value, { headers }),
        );
        if (this.owner !== owner) break;
        this.persist(
          'pending',
          this.read<Operation[]>('pending', []).filter((x) => x.id !== op.id),
        );
        operations = this.read('pending', []);
      }
      if (this.owner === owner) {
        const library = await firstValueFrom(
          this.http.get<{ follows: string[]; history: HistoryItem[] }>(API + '/library', {
            headers,
          }),
        );
        if (this.owner === owner && !this.read<Operation[]>('pending', []).length) {
          this.followsSubject.next(library.follows);
          this.historySubject.next(library.history);
          this.persist('follows', library.follows);
          this.persist('history', library.history);
          this.syncMessage.set('Đã đồng bộ');
        }
      }
      succeeded = true;
    } catch {
      if (this.owner === owner)
        this.syncMessage.set(
          'Chưa đồng bộ được. Dữ liệu đã giữ trên thiết bị; thử lại khi có mạng hoặc đăng nhập lại.',
        );
    } finally {
      this.syncing = false;
      if (this.owner !== owner || (succeeded && this.read<Operation[]>('pending', []).length))
        void this.sync();
    }
  }
  importGuest() {
    if (this.owner === 'guest') return;
    let follows: string[] = [],
      history: HistoryItem[] = [];
    try {
      follows = JSON.parse(localStorage.getItem('raiku_follows') || '[]');
      history = JSON.parse(localStorage.getItem('raiku_history') || '[]');
    } catch {
      return;
    }
    for (const id of follows) if (!this.isFollowed(id)) this.toggleFollow(id);
    for (const item of history)
      if (!this.historySubject.value.some((h) => h.mangaId === item.mangaId))
        this.saveHistory(item);
  }
  getMangas(): Observable<MangaItem[]> {
    return this.http.get<{ data: MangaItem[] }>(API + '/manga/').pipe(map((r) => r.data));
  }
  getManga(id: string): Observable<MangaItem> {
    return this.http
      .get<MangaItem>(API + '/manga/' + id)
      .pipe(catchError(() => from(this.offline.manga(id))));
  }
  getChapter(mangaId: string, id: string): Observable<ChapterDetail> {
    return this.http
      .get<ChapterDetail>(API + '/manga/' + mangaId + '/chapters/' + id)
      .pipe(catchError(() => from(this.offline.chapter(mangaId, id))));
  }
  searchMangas(q: string): Observable<MangaItem[]> {
    const query = q.trim().toLocaleLowerCase('vi');
    return query
      ? this.getMangas().pipe(
          map((all) =>
            all.filter((m) =>
              [m.title, m.author, m.genres].some((s) => s?.toLocaleLowerCase('vi').includes(query)),
            ),
          ),
        )
      : of([]);
  }
  isFollowed(id: string) {
    return this.followed().includes(id);
  }
  toggleFollow(id: string) {
    const followed = !this.isFollowed(id);
    const list = followed
      ? [...this.followsSubject.value, id]
      : this.followsSubject.value.filter((x) => x !== id);
    this.followsSubject.next(list);
    this.persist('follows', list);
    this.queue('follow', id, { followed });
  }
  saveHistory(item: HistoryItem) {
    const list = [
      item,
      ...this.historySubject.value.filter((h) => h.mangaId !== item.mangaId),
    ].slice(0, 200);
    this.historySubject.next(list);
    this.persist('history', list);
    this.queue('history', item.mangaId, { chapterId: item.chapterId, page: item.page || 0 });
  }
  lastRead(id: string) {
    return this.history().find((h) => h.mangaId === id);
  }
  removeHistory(id: string) {
    const list = this.historySubject.value.filter((h) => h.mangaId !== id);
    this.historySubject.next(list);
    this.persist('history', list);
    this.queue('remove', id, {});
  }
  recordRead(mangaId: string, chapterId: string) {
    let visitor = localStorage.getItem('raiku_reader_id');
    if (!visitor) {
      visitor = crypto.randomUUID();
      localStorage.setItem('raiku_reader_id', visitor);
    }
    this.http
      .post(
        API + '/reads/' + mangaId + '/' + chapterId,
        {},
        { headers: this.auth.headers.set('X-Reader-Id', visitor) },
      )
      .subscribe({ error: () => {} });
  }
}
