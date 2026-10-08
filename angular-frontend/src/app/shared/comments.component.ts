import { Component, Input, OnChanges, ChangeDetectorRef, DestroyRef } from '@angular/core';
import { Subject, takeUntil } from 'rxjs';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../services/auth.service';
import { API } from '../services/api';
interface Comment {
  id: string;
  parent_id: string | null;
  body: string;
  created_at: string;
  user_id: string;
  name: string;
  avatar_url: string;
  likes: number;
  liked: boolean;
}
@Component({
  selector: 'app-comments',
  standalone: false,
  template: ` <section class="comments">
    <h2>
      {{ 'Bình luận' | translate }}<small>({{ total }})</small>
    </h2>
    <p class="text-sakura text-sm" role="alert">{{ error | translate }}</p>
    <div class="rating">
      <span>★ {{ rating.average }}/5 · {{ rating.count }} {{ 'đánh giá' | translate }}</span
      ><button
        *ngFor="let score of [1, 2, 3, 4, 5]"
        [disabled]="!auth.isLoggedIn()"
        [class.selected]="score <= rating.mine"
        (click)="rate(score)"
        [attr.aria-label]="'Đánh giá ' + score + ' sao'"
      >
        ★
      </button>
    </div>
    <form *ngIf="auth.isLoggedIn(); else signIn" (ngSubmit)="send()">
      <p *ngIf="replyTo">
        {{ 'Đang trả lời' | translate }} {{ replyTo.name }}
        <button type="button" (click)="replyTo = null">{{ '×' | translate }}</button>
      </p>
      <textarea
        [attr.aria-label]="'Nội dung bình luận' | translate"
        [(ngModel)]="body"
        name="body"
        maxlength="2000"
        required
        [placeholder]="'Chia sẻ cảm nhận của bạn…' | translate"
      ></textarea
      ><button class="pill-button" [disabled]="busy || !body.trim()">
        {{ (busy ? 'Đang gửi…' : 'Gửi bình luận') | translate }}
      </button>
    </form>
    <ng-template #signIn
      ><p>
        <a routerLink="/account" class="text-sakura">{{ 'Đăng nhập' | translate }}</a>
        {{ 'để bình luận và đánh giá.' | translate }}
      </p></ng-template
    >
    <div *ngIf="loading" role="status">{{ 'Đang tải bình luận…' | translate }}</div>
    <p *ngIf="!loading && !items.length" class="text-gray-400 my-6">
      {{ 'Chưa có bình luận. Hãy là người đầu tiên chia sẻ.' | translate }}
    </p>
    <article *ngFor="let c of items">
      <img appImageFallback [src]="c.avatar_url || '/assets/avatar_login.webp'" alt="" />
      <div class="comment-body">
        <strong>{{ c.name }}</strong
        ><small>{{ c.created_at | date: 'dd/MM/yyyy HH:mm' }}</small>
        <p *ngIf="c.parent_id" class="reply-label">{{ '↳ Trả lời bình luận' | translate }}</p>
        <p>{{ c.body }}</p>
        <div class="comment-actions">
          <button (click)="like(c)" [disabled]="!auth.isLoggedIn()">
            {{ c.liked ? '♥' : '♡' }} {{ c.likes }}</button
          ><button *ngIf="auth.isLoggedIn()" (click)="replyTo = c">
            {{ 'Trả lời' | translate }}</button
          ><button
            *ngIf="c.user_id === auth.currentUser?.id"
            (click)="editing = c.id; editBody = c.body"
          >
            {{ 'Sửa' | translate }}</button
          ><button *ngIf="c.user_id === auth.currentUser?.id" (click)="remove(c)">
            {{ 'Xóa' | translate }}
          </button>
        </div>
        <form *ngIf="editing === c.id" (ngSubmit)="saveEdit(c)">
          <textarea
            name="edit"
            [attr.aria-label]="'Sửa bình luận' | translate"
            [(ngModel)]="editBody"
            maxlength="2000"
            required
          ></textarea
          ><button>{{ 'Lưu' | translate }}</button
          ><button type="button" (click)="editing = ''">{{ 'Hủy' | translate }}</button>
        </form>
      </div>
    </article>
    <div class="comment-actions" *ngIf="pages > 1">
      <button [disabled]="page <= 1" (click)="load(page - 1)">
        {{ '‹ Trang trước' | translate }}</button
      >{{ page }}/{{ pages
      }}<button [disabled]="page >= pages" (click)="load(page + 1)">Trang sau ›</button>
    </div>
  </section>`,
  styles: [
    `
      .comments {
        margin: 32px 0;
        max-width: 1000px;
      }
      .comments h2 {
        font-size: 22px;
        margin-bottom: 16px;
      }
      .rating {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        margin: 16px 0;
        color: #aaa;
      }
      .rating .selected {
        color: var(--sakura);
      }
      textarea {
        width: 100%;
        background: #1c1e24;
        border: 1px solid #ffffff20;
        border-radius: 10px;
        padding: 12px;
        min-height: 90px;
        margin: 10px 0;
        resize: vertical;
      }
      article {
        display: flex;
        gap: 12px;
        border-bottom: 1px solid #ffffff12;
        padding: 20px 0;
      }
      article > img {
        width: 36px;
        height: 36px;
        border-radius: 50%;
      }
      .comment-body {
        flex: 1;
        min-width: 0;
      }
      .comment-body small {
        color: #888;
        font-size: 10px;
        margin-left: 12px;
      }
      .comment-body p {
        margin: 8px 0;
        white-space: pre-wrap;
        overflow-wrap: anywhere;
      }
      .reply-label {
        font-size: 11px;
        color: var(--sakura);
      }
      .comment-actions {
        display: flex;
        gap: 14px;
        align-items: center;
        font-size: 12px;
        color: #aaa;
      }
      .comment-actions button:hover {
        color: var(--sakura);
      }
    `,
  ],
})
export class CommentsComponent implements OnChanges {
  @Input({ required: true }) mangaId = '';
  items: Comment[] = [];
  total = 0;
  pages = 0;
  page = 1;
  body = '';
  busy = false;
  loading = false;
  error = '';
  replyTo: Comment | null = null;
  editing = '';
  editBody = '';
  rating = { average: 0, count: 0, mine: 0 };
  private changed = new Subject<void>();
  constructor(
    private http: HttpClient,
    public auth: AuthService,
    private cdr: ChangeDetectorRef,
    private destroyRef: DestroyRef,
  ) {
    this.auth.currentUser$.pipe(takeUntilDestroyed(destroyRef)).subscribe(() => {
      if (this.mangaId) {
        this.load();
        this.loadRating();
      }
    });
  }
  ngOnChanges() {
    this.changed.next();
    this.page = 1;
    this.replyTo = null;
    this.items = [];
    this.body = '';
    this.editing = '';
    this.busy = false;
    this.load();
    this.loadRating();
  }
  load(page = 1) {
    this.loading = true;
    this.error = '';
    this.page = page;
    const id = this.mangaId;
    this.http
      .get<{ data: Comment[]; total: number; pages: number }>(
        API + '/manga/' + id + '/comments?page=' + page,
        { headers: this.auth.headers },
      )
      .pipe(takeUntil(this.changed), takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (r) => {
          if (id !== this.mangaId || this.page !== page) return;
          this.items = r.data;
          this.total = r.total;
          this.pages = r.pages;
          this.loading = false;
          this.cdr.detectChanges();
        },
        error: () => {
          if (id !== this.mangaId || this.page !== page) return;
          this.error = 'Không tải được bình luận';
          this.loading = false;
          this.cdr.detectChanges();
        },
      });
  }
  send() {
    if (this.busy || !this.body.trim()) return;
    this.busy = true;
    this.http
      .post(
        API + '/manga/' + this.mangaId + '/comments',
        { body: this.body, parent_id: this.replyTo?.id },
        { headers: this.auth.headers },
      )
      .pipe(takeUntil(this.changed), takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: () => {
          this.body = '';
          this.replyTo = null;
          this.busy = false;
          this.load();
        },
        error: (e) => this.fail(e),
      });
  }
  remove(c: Comment) {
    this.http
      .delete(API + '/comments/' + c.id, { headers: this.auth.headers })
      .pipe(takeUntil(this.changed), takeUntilDestroyed(this.destroyRef))
      .subscribe({ next: () => this.load(this.page), error: (e) => this.fail(e) });
  }
  saveEdit(c: Comment) {
    this.http
      .put(API + '/comments/' + c.id, { body: this.editBody }, { headers: this.auth.headers })
      .pipe(takeUntil(this.changed), takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: () => {
          this.editing = '';
          this.load(this.page);
        },
        error: (e) => this.fail(e),
      });
  }
  like(c: Comment) {
    this.http
      .put(API + '/comments/' + c.id + '/like', { liked: !c.liked }, { headers: this.auth.headers })
      .pipe(takeUntil(this.changed), takeUntilDestroyed(this.destroyRef))
      .subscribe({ next: () => this.load(this.page), error: (e) => this.fail(e) });
  }
  loadRating() {
    this.http
      .get<typeof this.rating>(API + '/manga/' + this.mangaId + '/rating', {
        headers: this.auth.headers,
      })
      .pipe(takeUntil(this.changed), takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (r) => {
          this.rating = r;
          this.cdr.detectChanges();
        },
        error: () => {},
      });
  }
  rate(score: number) {
    this.http
      .put<typeof this.rating>(
        API + '/manga/' + this.mangaId + '/rating',
        { score },
        { headers: this.auth.headers },
      )
      .pipe(takeUntil(this.changed), takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (r) => {
          this.rating = r;
          this.cdr.detectChanges();
        },
        error: (e) => this.fail(e),
      });
  }
  fail(e: any) {
    this.busy = false;
    this.error = e.error?.message || 'Thao tác thất bại. Vui lòng thử lại.';
    this.cdr.detectChanges();
  }
}
