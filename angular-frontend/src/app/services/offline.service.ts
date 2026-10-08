import { Injectable, signal } from '@angular/core';
import type { MangaItem, ChapterDetail } from './manga.service';
export interface Download {
  key: string;
  manga: MangaItem;
  chapter: ChapterDetail;
  pages: Blob[];
  cover?: Blob;
  savedAt: string;
  bytes: number;
}
@Injectable({ providedIn: 'root' })
export class OfflineService {
  downloads = signal<Download[]>([]);
  progress = signal('');
  busy = signal(false);
  private controller?: AbortController;
  private async db(): Promise<IDBDatabase> {
    return new Promise((resolve, reject) => {
      const r = indexedDB.open('raiku-offline', 2);
      r.onupgradeneeded = () => {
        for (const name of ['chapters', 'partials'])
          if (!r.result.objectStoreNames.contains(name))
            r.result.createObjectStore(name, { keyPath: 'key' });
      };
      r.onsuccess = () => resolve(r.result);
      r.onerror = () => reject(r.error);
    });
  }
  private async readAll(): Promise<Download[]> {
    const db = await this.db();
    try {
      return await new Promise((resolve, reject) => {
        const r = db.transaction('chapters').objectStore('chapters').getAll();
        r.onsuccess = () => resolve(r.result);
        r.onerror = () => reject(r.error);
      });
    } finally {
      db.close();
    }
  }
  async refresh() {
    this.downloads.set(await this.readAll());
  }
  private async partial(key: string): Promise<Download | undefined> {
    const db = await this.db();
    try {
      return await new Promise((resolve, reject) => {
        const r = db.transaction('partials').objectStore('partials').get(key);
        r.onsuccess = () => resolve(r.result);
        r.onerror = () => reject(r.error);
      });
    } finally {
      db.close();
    }
  }
  private async persistPartial(row: Download) {
    const db = await this.db();
    try {
      await new Promise<void>((resolve, reject) => {
        const tx = db.transaction('partials', 'readwrite');
        tx.objectStore('partials').put(row);
        tx.oncomplete = () => resolve();
        tx.onerror = () => reject(tx.error);
      });
    } finally {
      db.close();
    }
  }
  async download(manga: MangaItem, chapter: ChapterDetail) {
    if (this.busy()) return;
    this.busy.set(true);
    this.controller = new AbortController();
    try {
      const previous = await this.partial(manga.id + ':' + chapter.id);
      const pages: Blob[] =
        previous && JSON.stringify(previous.chapter.images) === JSON.stringify(chapter.images)
          ? previous.pages
          : [];
      for (let i = pages.length; i < chapter.images.length; i++) {
        this.progress.set(`Đang tải trang ${i + 1}/${chapter.images.length}`);
        const res = await fetch(chapter.images[i].image_url, {
          signal: AbortSignal.any([this.controller.signal, AbortSignal.timeout(20000)]),
          mode: 'cors',
        });
        if (!res.ok) throw Error('Không tải được ảnh trang ' + (i + 1));
        const blob = await res.blob();
        if (!blob.type.startsWith('image/')) throw Error('Dữ liệu trang không phải ảnh');
        pages.push(blob);
        await this.persistPartial({
          key: manga.id + ':' + chapter.id,
          manga,
          chapter,
          pages,
          savedAt: new Date().toISOString(),
          bytes: pages.reduce((n, b) => n + b.size, 0),
        });
      }
      if (!pages.length) throw Error('Chương chưa có ảnh');
      let cover: Blob | undefined;
      try {
        const r = await fetch(manga.cover_image_url, {
          signal: AbortSignal.any([this.controller.signal, AbortSignal.timeout(3000)]),
          mode: 'cors',
        });
        if (r.ok) {
          const b = await r.blob();
          if (b.type.startsWith('image/')) cover = b;
        }
      } catch (e) {
        if (this.controller.signal.aborted) throw e;
      }
      const record: Download = {
        key: manga.id + ':' + chapter.id,
        manga,
        chapter,
        pages,
        cover,
        savedAt: new Date().toISOString(),
        bytes: pages.reduce((n, b) => n + b.size, cover?.size || 0),
      };
      const db = await this.db();
      try {
        await new Promise<void>((resolve, reject) => {
          const tx = db.transaction(['chapters', 'partials'], 'readwrite');
          tx.objectStore('chapters').put(record);
          tx.objectStore('partials').delete(record.key);
          tx.oncomplete = () => resolve();
          tx.onerror = () => reject(tx.error);
          tx.onabort = () => reject(tx.error);
        });
      } finally {
        db.close();
      }
      await this.refresh();
      this.progress.set('Đã lưu chương để đọc offline');
      return true;
    } catch (e) {
      this.progress.set(
        this.controller.signal.aborted
          ? 'Đã tạm dừng. Tải lại chương để tiếp tục'
          : e instanceof Error
            ? e.message
            : 'Không đủ dung lượng hoặc nguồn ảnh không cho phép tải.',
      );
      return false;
    } finally {
      this.busy.set(false);
    }
  }
  cancel() {
    this.controller?.abort();
  }
  async remove(key: string) {
    const db = await this.db();
    try {
      await new Promise<void>((resolve, reject) => {
        const tx = db.transaction('chapters', 'readwrite');
        tx.objectStore('chapters').delete(key);
        tx.oncomplete = () => resolve();
        tx.onerror = () => reject(tx.error);
      });
    } finally {
      db.close();
    }
    await this.refresh();
  }
  async manga(id: string): Promise<MangaItem> {
    const all = await this.readAll();
    const records = all.filter((d) => d.manga.id === id);
    if (!records.length) throw Error('Truyện chưa tải xuống');
    return {
      ...records[0].manga,
      chapters: records
        .map((r) => ({
          id: r.chapter.id,
          title: r.chapter.title,
          chapter_number: r.chapter.chapter_number,
        }))
        .sort((a, b) => a.chapter_number - b.chapter_number),
    };
  }
  async chapter(mangaId: string, id: string): Promise<ChapterDetail> {
    const row = (await this.readAll()).find((d) => d.key === mangaId + ':' + id);
    if (!row) throw Error('Chương chưa tải xuống');
    return {
      ...row.chapter,
      images: row.chapter.images.map((im, i) => ({
        ...im,
        image_url: URL.createObjectURL(row.pages[i]),
      })),
    };
  }
}
