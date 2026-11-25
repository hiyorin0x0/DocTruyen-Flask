import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, HostListener, Injectable, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';

@Injectable({ providedIn: 'root' })
export class AiRecommenderService {
  readonly isOpen = signal(false);

  open(): void {
    this.isOpen.set(true);
  }

  close(): void {
    this.isOpen.set(false);
  }

  toggle(): void {
    this.isOpen.update((v) => !v);
  }
}

interface AiRecommendation {
  id: string;
  title: string;
  author: string;
  cover_image_url: string;
  genres: string;
  status: string;
  match_score: number;
  reason: string;
  latest_chapter_number?: number | null;
}

interface AiRecommendResponse {
  model: string;
  summary: string;
  recommendations: AiRecommendation[];
}

@Component({
  selector: 'app-ai-recommender',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  template: `
    <div *ngIf="service.isOpen()" class="ai-backdrop" (click)="close()">
      <section class="ai-modal" (click)="$event.stopPropagation()" role="dialog" aria-modal="true">
        <header class="ai-header">
          <div class="ai-title-wrap">
            <span class="ai-icon-box" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 0 0-2.456 2.456Z"
                />
              </svg>
            </span>
            <div>
              <h2>Gợi ý truyện bằng AI</h2>
              <p>Mô tả thể loại hoặc tâm trạng bạn muốn đọc để AI lọc ra bộ truyện phù hợp nhất</p>
            </div>
          </div>
          <button type="button" class="ai-close" (click)="close()" aria-label="Đóng">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12" />
            </svg>
          </button>
        </header>

        <div class="ai-chips">
          <button
            *ngFor="let chip of quickPrompts"
            type="button"
            class="ai-chip"
            [class.is-active]="prompt() === chip.prompt"
            (click)="selectChip(chip.prompt)"
          >
            {{ chip.label }}
          </button>
        </div>

        <form class="ai-form" (ngSubmit)="submit()">
          <input
            type="text"
            name="aiPrompt"
            class="ai-input"
            [ngModel]="prompt()"
            (ngModelChange)="prompt.set($event)"
            placeholder="Ví dụ: Truyện hành động kịch tính, thế giới phép thuật hoặc đã hoàn thành..."
            maxlength="500"
            [disabled]="loading()"
          />
          <button type="submit" class="ai-submit" [disabled]="loading() || !prompt().trim()">
            <span *ngIf="!loading()">Tìm truyện</span>
            <span *ngIf="loading()">Đang phân tích...</span>
          </button>
        </form>

        <div *ngIf="error()" class="ai-error">{{ error() }}</div>

        <div *ngIf="loading()" class="ai-loading">
          <div class="ai-progress-track"><div class="ai-progress-bar"></div></div>
          <p>Đang đối chiếu sở thích với kho truyện của Raiku...</p>
          <div class="ai-skeleton-row" *ngFor="let i of [1, 2, 3]">
            <div class="ai-skel-cover"></div>
            <div class="ai-skel-lines">
              <div class="ai-skel-line short"></div>
              <div class="ai-skel-line"></div>
              <div class="ai-skel-line med"></div>
            </div>
          </div>
        </div>

        <div *ngIf="!loading() && results().length > 0" class="ai-results">
          <div class="ai-summary-bar">
            <p class="ai-summary">{{ summary() }}</p>
            <span class="ai-model-tag">{{ modelUsed() }}</span>
          </div>

          <div class="ai-card-list">
            <button
              *ngFor="let item of results(); let idx = index"
              type="button"
              class="ai-rec-card"
              [style.animation-delay.ms]="idx * 70"
              (click)="openManga(item.id)"
            >
              <img
                class="ai-rec-cover"
                [src]="item.cover_image_url"
                [alt]="item.title"
                referrerpolicy="no-referrer"
              />
              <div class="ai-rec-body">
                <div class="ai-rec-top">
                  <h3>{{ item.title }}</h3>
                  <span class="ai-match-pill">{{ item.match_score }}% phù hợp</span>
                </div>
                <div class="ai-rec-meta">
                  <span>{{ item.genres || 'Đa thể loại' }}</span>
                  <span>•</span>
                  <span>{{ item.status }}</span>
                  <span *ngIf="item.latest_chapter_number">• Chương {{ item.latest_chapter_number }}</span>
                </div>
                <p class="ai-rec-reason">{{ item.reason }}</p>
              </div>
              <svg class="ai-rec-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path stroke-linecap="round" stroke-linejoin="round" d="m8.25 4.5 7.5 7.5-7.5 7.5" />
              </svg>
            </button>
          </div>
        </div>
      </section>
    </div>
  `,
  styles: [`
    .ai-backdrop {
      position: fixed;
      inset: 0;
      z-index: 120;
      background: rgba(10, 12, 17, 0.72);
      backdrop-filter: blur(8px);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 16px;
      animation: aiFadeIn 0.2s ease;
    }
    .ai-modal {
      width: min(680px, 100%);
      max-height: 86vh;
      overflow-y: auto;
      background: #14161b;
      border: 1px solid rgba(255, 255, 255, 0.09);
      border-radius: 18px;
      padding: 22px;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
      animation: aiModalIn 0.28s cubic-bezier(0.32, 0.72, 0, 1);
    }
    .ai-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 16px;
    }
    .ai-title-wrap { display: flex; gap: 12px; align-items: center; }
    .ai-icon-box {
      width: 38px; height: 38px; border-radius: 10px;
      display: grid; place-items: center;
      background: rgba(242, 127, 181, 0.12);
      color: #f27fb5;
      border: 1px solid rgba(242, 127, 181, 0.24);
      flex-shrink: 0;
    }
    .ai-icon-box svg { width: 20px; height: 20px; }
    .ai-header h2 { margin: 0; font-size: 16.5px; font-weight: 600; color: #fff; }
    .ai-header p { margin: 2px 0 0; font-size: 12.5px; color: #9ca3af; }
    .ai-close {
      background: transparent; border: 1px solid rgba(255,255,255,0.08);
      color: #9ca3af; width: 32px; height: 32px; border-radius: 999px;
      display: grid; place-items: center; cursor: pointer;
    }
    .ai-close svg { width: 16px; height: 16px; }
    .ai-close:hover { background: rgba(255,255,255,0.08); color: #fff; }

    .ai-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
    .ai-chip {
      padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 500;
      background: #1c1e24; color: #d1d5db;
      border: 1px solid rgba(255,255,255,0.08); cursor: pointer;
    }
    .ai-chip:hover, .ai-chip.is-active {
      background: rgba(242,127,181,0.14); border-color: rgba(242,127,181,0.45); color: #f8c1d5;
    }

    .ai-form { display: flex; gap: 10px; margin-bottom: 16px; }
    @media (max-width: 560px) { .ai-form { flex-direction: column; } }
    .ai-input {
      flex: 1; padding: 11px 15px; border-radius: 999px;
      background: #111319; border: 1px solid rgba(255,255,255,0.12);
      color: #fff; font-size: 13.5px; outline: none;
    }
    .ai-input:focus { border-color: rgba(242,127,181,0.65); }
    .ai-submit {
      padding: 11px 20px; border-radius: 999px; border: none;
      background: #f27fb5; color: #16131a; font-weight: 600; font-size: 13.5px;
      cursor: pointer; white-space: nowrap;
    }
    .ai-submit:hover:not(:disabled) { filter: brightness(1.06); }
    .ai-submit:disabled { opacity: 0.5; cursor: not-allowed; }

    .ai-error {
      padding: 10px 14px; border-radius: 10px; background: rgba(248,113,113,0.12);
      border: 1px solid rgba(248,113,113,0.3); color: #fca5a5; font-size: 13px; margin-bottom: 12px;
    }

    .ai-loading p { font-size: 12.5px; color: #9ca3af; margin: 10px 0 12px; }
    .ai-progress-track { height: 2px; border-radius: 2px; background: rgba(255,255,255,0.08); overflow: hidden; }
    .ai-progress-bar {
      height: 100%; width: 40%; background: #f27fb5;
      animation: aiSlide 1.1s cubic-bezier(0.4, 0, 0.2, 1) infinite;
    }
    .ai-skeleton-row {
      display: flex; gap: 12px; padding: 10px; border-radius: 12px;
      background: #1c1e24; margin-bottom: 8px;
    }
    .ai-skel-cover { width: 52px; height: 72px; border-radius: 8px; background: rgba(255,255,255,0.06); animation: aiPulse 1.3s infinite; }
    .ai-skel-lines { flex: 1; display: flex; flex-direction: column; gap: 8px; justify-content: center; }
    .ai-skel-line { height: 10px; border-radius: 5px; background: rgba(255,255,255,0.06); animation: aiPulse 1.3s infinite; }
    .ai-skel-line.short { width: 38%; }
    .ai-skel-line.med { width: 68%; }

    .ai-summary-bar {
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
      margin-bottom: 12px; padding: 10px 14px; border-radius: 12px;
      background: #1c1e24; border: 1px solid rgba(255,255,255,0.07);
    }
    .ai-summary { margin: 0; font-size: 13px; color: #e5e7eb; flex: 1; }
    .ai-model-tag {
      font-size: 11px; font-weight: 500; padding: 3px 9px; border-radius: 999px;
      background: rgba(242,127,181,0.12); color: #f27fb5;
    }

    .ai-card-list { display: flex; flex-direction: column; gap: 8px; }
    .ai-rec-card {
      width: 100%; text-align: left; display: flex; align-items: center; gap: 14px;
      padding: 11px; border-radius: 12px; cursor: pointer;
      background: #1c1e24; border: 1px solid rgba(255,255,255,0.06);
      animation: aiCardIn 0.3s cubic-bezier(0.32, 0.72, 0, 1) both;
    }
    .ai-rec-card:hover { border-color: rgba(242,127,181,0.45); background: #21242c; }
    .ai-rec-cover { width: 54px; height: 74px; object-fit: cover; border-radius: 8px; background: #111319; flex-shrink: 0; }
    .ai-rec-body { flex: 1; min-width: 0; }
    .ai-rec-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .ai-rec-top h3 { margin: 0; font-size: 14.5px; font-weight: 600; color: #fff; }
    .ai-match-pill {
      font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 999px;
      background: rgba(242,127,181,0.15); color: #f8c1d5; white-space: nowrap;
    }
    .ai-rec-meta { display: flex; gap: 6px; flex-wrap: wrap; font-size: 11.5px; color: #9ca3af; margin: 3px 0 5px; }
    .ai-rec-reason { margin: 0; font-size: 12.5px; color: #d1d5db; line-height: 1.45; }
    .ai-rec-arrow { width: 16px; height: 16px; color: #9ca3af; flex-shrink: 0; }
    .ai-rec-card:hover .ai-rec-arrow { color: #f27fb5; transform: translateX(2px); }

    @keyframes aiFadeIn { from { opacity: 0; } to { opacity: 1; } }
    @keyframes aiModalIn {
      from { opacity: 0; transform: translateY(14px) scale(0.97); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes aiSlide {
      0% { transform: translateX(-100%); }
      100% { transform: translateX(300%); }
    }
    @keyframes aiPulse { 0%, 100% { opacity: 0.45; } 50% { opacity: 0.85; } }
    @keyframes aiCardIn {
      from { opacity: 0; transform: translateY(8px); }
      to { opacity: 1; transform: translateY(0); }
    }
  `],
})
export class AiRecommenderComponent {
  readonly service = inject(AiRecommenderService);
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);

  readonly prompt = signal('');
  readonly loading = signal(false);
  readonly error = signal('');
  readonly summary = signal('');
  readonly modelUsed = signal('');
  readonly results = signal<AiRecommendation[]>([]);

  readonly quickPrompts = [
    { label: 'Hành động kịch tính', prompt: 'Mình thích truyện hành động kịch tính, chiến đấu mãn nhãn' },
    { label: 'Giả tưởng chữa lành', prompt: 'Tìm giúp mình bộ truyện giả tưởng nhẹ nhàng, sâu lắng và chữa lành' },
    { label: 'Hài hước học đường', prompt: 'Truyện hài hước, tình cảm học đường giải trí vui vẻ' },
    { label: 'Đã hoàn thành', prompt: 'Gợi ý những bộ truyện hay đã hoàn thành để mình đọc liền mạch' },
    { label: 'Thăng cấp hầm ngục', prompt: 'Truyện main bá đạo, thăng cấp vượt hầm ngục hoặc săn quái' },
  ];

  @HostListener('document:keydown.escape')
  onEscape(): void {
    if (this.service.isOpen()) this.close();
  }

  close(): void {
    this.service.close();
  }

  selectChip(text: string): void {
    this.prompt.set(text);
    this.submit();
  }

  submit(): void {
    const q = this.prompt().trim();
    if (!q || this.loading()) return;
    this.loading.set(true);
    this.error.set('');
    this.http.post<AiRecommendResponse>('/api/ai/recommend', { prompt: q }).subscribe({
      next: (res) => {
        this.summary.set(res.summary || '');
        this.modelUsed.set(res.model || 'AI Recommender');
        this.results.set(res.recommendations || []);
        this.loading.set(false);
      },
      error: (err) => {
        this.error.set(err?.error?.message || 'Không thể kết nối AI lúc này. Vui lòng thử lại.');
        this.loading.set(false);
      },
    });
  }

  openManga(id: string): void {
    this.close();
    this.router.navigate(['/comic', id]);
  }
}
