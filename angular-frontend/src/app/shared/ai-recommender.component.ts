import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';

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
    <!-- Floating Sakura AI Trigger Button -->
    <button
      type="button"
      class="ai-fab"
      (click)="open()"
      aria-label="Mở trợ lý AI gợi ý truyện"
    >
      <span class="ai-fab-ring"></span>
      <span class="ai-fab-sparkle">✨</span>
      <span class="ai-fab-label">AI Gợi ý truyện</span>
    </button>

    <!-- Backdrop & Modal -->
    <div *ngIf="isOpen()" class="ai-backdrop" (click)="close()">
      <section class="ai-modal" (click)="$event.stopPropagation()" role="dialog" aria-modal="true">
        <header class="ai-header">
          <div class="ai-title-wrap">
            <span class="ai-badge-icon">✨</span>
            <div>
              <h2>Trợ lý AI Tìm Truyện Hợp Gu</h2>
              <p>Mô tả tâm trạng hoặc thể loại bạn thích — AI miễn phí sẽ chọn bộ truyện chuẩn nhất</p>
            </div>
          </div>
          <button type="button" class="ai-close" (click)="close()" aria-label="Đóng">✕</button>
        </header>

        <div class="ai-chips">
          <button
            *ngFor="let chip of quickPrompts"
            type="button"
            class="ai-chip"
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
            placeholder="VD: Mình thích truyện hành động kịch tính, phép thuật hoặc đã hoàn thành..."
            maxlength="500"
            [disabled]="loading()"
          />
          <button type="submit" class="ai-submit" [disabled]="loading() || !prompt().trim()">
            <span *ngIf="!loading()">Tìm với AI ✨</span>
            <span *ngIf="loading()" class="ai-dots">Đang phân tích...</span>
          </button>
        </form>

        <div *ngIf="error()" class="ai-error">{{ error() }}</div>

        <!-- Animated Loading Skeleton -->
        <div *ngIf="loading()" class="ai-loading">
          <div class="ai-pulse-bar"></div>
          <p>AI đang đọc thư viện truyện và chấm điểm độ phù hợp cho bạn...</p>
          <div class="ai-skeleton-row" *ngFor="let i of [1, 2, 3]">
            <div class="ai-skel-cover"></div>
            <div class="ai-skel-lines">
              <div class="ai-skel-line short"></div>
              <div class="ai-skel-line"></div>
              <div class="ai-skel-line med"></div>
            </div>
          </div>
        </div>

        <!-- Results -->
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
              [style.animation-delay.ms]="idx * 90"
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
                  <span class="ai-match-pill">{{ item.match_score }}% Hợp gu</span>
                </div>
                <div class="ai-rec-meta">
                  <span>{{ item.genres || 'Đa thể loại' }}</span>
                  <span>•</span>
                  <span>{{ item.status }}</span>
                  <span *ngIf="item.latest_chapter_number">• Ch. {{ item.latest_chapter_number }}</span>
                </div>
                <p class="ai-rec-reason">{{ item.reason }}</p>
              </div>
              <span class="ai-rec-arrow">→</span>
            </button>
          </div>
        </div>
      </section>
    </div>
  `,
  styles: [`
    .ai-fab {
      position: fixed;
      right: 24px;
      bottom: 28px;
      z-index: 80;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 12px 20px;
      border-radius: 999px;
      border: 1px solid rgba(242, 127, 181, 0.65);
      background: linear-gradient(135deg, #f27fb5 0%, #c85595 100%);
      color: #141118;
      font-weight: 700;
      font-size: 13.5px;
      cursor: pointer;
      box-shadow: 0 10px 28px rgba(242, 127, 181, 0.42), 0 0 0 1px rgba(255,255,255,0.18) inset;
      transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease;
      animation: aiFabFloat 3.2s ease-in-out infinite;
    }
    .ai-fab:hover {
      transform: translateY(-4px) scale(1.04);
      box-shadow: 0 16px 36px rgba(242, 127, 181, 0.58);
    }
    .ai-fab-ring {
      position: absolute;
      inset: -4px;
      border-radius: 999px;
      border: 2px solid rgba(242, 127, 181, 0.55);
      animation: aiPulseRing 2.2s cubic-bezier(0.215, 0.61, 0.355, 1) infinite;
      pointer-events: none;
    }
    .ai-fab-sparkle { font-size: 16px; }
    @media (max-width: 768px) {
      .ai-fab { bottom: 78px; right: 16px; padding: 10px 16px; }
    }

    .ai-backdrop {
      position: fixed;
      inset: 0;
      z-index: 120;
      background: rgba(7, 9, 14, 0.76);
      backdrop-filter: blur(8px);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 16px;
      animation: aiFadeIn 0.22s ease;
    }
    .ai-modal {
      width: min(720px, 100%);
      max-height: 88vh;
      overflow-y: auto;
      background: linear-gradient(180deg, rgba(28, 30, 38, 0.98), rgba(17, 19, 25, 0.99));
      border: 1px solid rgba(242, 127, 181, 0.35);
      border-radius: 20px;
      padding: 24px;
      box-shadow: 0 24px 64px rgba(0, 0, 0, 0.65), 0 0 40px rgba(242, 127, 181, 0.14);
      animation: aiModalPop 0.28s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .ai-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 16px;
    }
    .ai-title-wrap { display: flex; gap: 12px; align-items: center; }
    .ai-badge-icon {
      width: 42px; height: 42px; border-radius: 12px;
      display: grid; place-items: center; font-size: 20px;
      background: linear-gradient(135deg, rgba(242,127,181,0.28), rgba(168,85,247,0.22));
      border: 1px solid rgba(242,127,181,0.45);
      flex-shrink: 0;
    }
    .ai-header h2 { margin: 0; font-size: 18px; font-weight: 700; color: #fff; }
    .ai-header p { margin: 3px 0 0; font-size: 12.5px; color: #b8beca; }
    .ai-close {
      background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.12);
      color: #d1d5db; width: 34px; height: 34px; border-radius: 10px; cursor: pointer;
      transition: background 0.2s, color 0.2s;
    }
    .ai-close:hover { background: rgba(242,127,181,0.2); color: #fff; }

    .ai-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
    .ai-chip {
      padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 500;
      background: rgba(255,255,255,0.05); color: #e5e7eb;
      border: 1px solid rgba(255,255,255,0.12); cursor: pointer;
      transition: all 0.2s ease;
    }
    .ai-chip:hover {
      background: rgba(242,127,181,0.2); border-color: #f27fb5; color: #fff;
      transform: translateY(-1px);
    }

    .ai-form { display: flex; gap: 10px; margin-bottom: 16px; }
    @media (max-width: 560px) { .ai-form { flex-direction: column; } }
    .ai-input {
      flex: 1; padding: 12px 15px; border-radius: 12px;
      background: #111319; border: 1px solid rgba(255,255,255,0.16);
      color: #fff; font-size: 13.5px; outline: none; transition: border-color 0.2s;
    }
    .ai-input:focus { border-color: #f27fb5; box-shadow: 0 0 0 3px rgba(242,127,181,0.18); }
    .ai-submit {
      padding: 12px 20px; border-radius: 12px; border: none;
      background: linear-gradient(135deg, #f27fb5, #d95b9c);
      color: #141118; font-weight: 700; font-size: 13.5px; cursor: pointer;
      white-space: nowrap; transition: transform 0.2s, filter 0.2s;
    }
    .ai-submit:hover:not(:disabled) { transform: translateY(-1px); filter: brightness(1.08); }
    .ai-submit:disabled { opacity: 0.55; cursor: not-allowed; }

    .ai-error {
      padding: 10px 14px; border-radius: 10px; background: rgba(248,113,113,0.15);
      border: 1px solid rgba(248,113,113,0.4); color: #fca5a5; font-size: 13px; margin-bottom: 12px;
    }

    .ai-loading { padding: 8px 0; }
    .ai-loading p { font-size: 13px; color: #f3d3e2; margin: 10px 0 14px; }
    .ai-pulse-bar {
      height: 3px; width: 100%; border-radius: 4px; overflow: hidden;
      background: rgba(242,127,181,0.18); position: relative;
    }
    .ai-pulse-bar::after {
      content: ''; position: absolute; inset: 0; width: 45%;
      background: linear-gradient(90deg, transparent, #f27fb5, transparent);
      animation: aiSlide 1.2s ease-in-out infinite;
    }
    .ai-skeleton-row {
      display: flex; gap: 14px; padding: 12px; border-radius: 12px;
      background: rgba(255,255,255,0.03); margin-bottom: 10px;
    }
    .ai-skel-cover {
      width: 56px; height: 76px; border-radius: 8px;
      background: rgba(255,255,255,0.08); animation: aiShimmer 1.4s infinite;
    }
    .ai-skel-lines { flex: 1; display: flex; flex-direction: column; gap: 8px; justify-content: center; }
    .ai-skel-line {
      height: 11px; border-radius: 6px; background: rgba(255,255,255,0.08);
      animation: aiShimmer 1.4s infinite;
    }
    .ai-skel-line.short { width: 42%; }
    .ai-skel-line.med { width: 70%; }

    .ai-summary-bar {
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
      margin-bottom: 12px; padding: 10px 14px; border-radius: 12px;
      background: rgba(242, 127, 181, 0.1); border: 1px solid rgba(242, 127, 181, 0.25);
    }
    .ai-summary { margin: 0; font-size: 13px; color: #fce7f3; flex: 1; }
    .ai-model-tag {
      font-size: 11px; font-weight: 600; padding: 3px 9px; border-radius: 999px;
      background: rgba(17,19,25,0.85); color: #f27fb5; border: 1px solid rgba(242,127,181,0.4);
    }

    .ai-card-list { display: flex; flex-direction: column; gap: 10px; }
    .ai-rec-card {
      width: 100%; text-align: left; display: flex; align-items: center; gap: 14px;
      padding: 12px; border-radius: 14px; cursor: pointer;
      background: #181a21; border: 1px solid rgba(255,255,255,0.08);
      transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
      animation: aiCardIn 0.35s cubic-bezier(0.22, 1, 0.36, 1) both;
    }
    .ai-rec-card:hover {
      transform: translateX(4px);
      border-color: rgba(242,127,181,0.65);
      box-shadow: 0 8px 24px rgba(242,127,181,0.16);
    }
    .ai-rec-cover {
      width: 58px; height: 80px; object-fit: cover; border-radius: 8px;
      background: #111319; flex-shrink: 0;
    }
    .ai-rec-body { flex: 1; min-width: 0; }
    .ai-rec-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .ai-rec-top h3 { margin: 0; font-size: 15px; font-weight: 700; color: #fff; }
    .ai-match-pill {
      font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 999px;
      background: rgba(242,127,181,0.2); color: #f8c1d5; white-space: nowrap;
    }
    .ai-rec-meta {
      display: flex; gap: 6px; flex-wrap: wrap; font-size: 11.5px; color: #9ca3af; margin: 4px 0 6px;
    }
    .ai-rec-reason { margin: 0; font-size: 12.5px; color: #d1d5db; line-height: 1.45; }
    .ai-rec-arrow { color: #f27fb5; font-size: 18px; font-weight: 700; padding-left: 4px; }

    @keyframes aiFabFloat {
      0%, 100% { transform: translateY(0); }
      50% { transform: translateY(-5px); }
    }
    @keyframes aiPulseRing {
      0% { transform: scale(1); opacity: 0.7; }
      100% { transform: scale(1.16); opacity: 0; }
    }
    @keyframes aiFadeIn { from { opacity: 0; } to { opacity: 1; } }
    @keyframes aiModalPop {
      from { opacity: 0; transform: translateY(16px) scale(0.96); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @keyframes aiSlide {
      0% { transform: translateX(-100%); }
      100% { transform: translateX(300%); }
    }
    @keyframes aiShimmer {
      0%, 100% { opacity: 0.4; }
      50% { opacity: 0.85; }
    }
    @keyframes aiCardIn {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }
  `],
})
export class AiRecommenderComponent {
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);

  readonly isOpen = signal(false);
  readonly prompt = signal('');
  readonly loading = signal(false);
  readonly error = signal('');
  readonly summary = signal('');
  readonly modelUsed = signal('');
  readonly results = signal<AiRecommendation[]>([]);

  readonly quickPrompts = [
    { label: '⚔️ Hành động kịch tính', prompt: 'Mình thích truyện hành động kịch tính, chiến đấu mãn nhãn' },
    { label: '🌸 Nhẹ nhàng chữa lành', prompt: 'Tìm giúp mình bộ truyện giả tưởng nhẹ nhàng, sâu lắng và chữa lành' },
    { label: '😂 Hài hước học đường', prompt: 'Truyện hài hước, tình cảm học đường giải trí vui vẻ' },
    { label: '✅ Truyện đã hoàn thành', prompt: 'Gợi ý những bộ truyện hay đã hoàn thành để mình cày liền mạch' },
    { label: '🔥 Main bá đạo thăng cấp', prompt: 'Truyện main bá đạo, thăng cấp vượt hầm ngục hoặc săn quái' },
  ];

  open(): void {
    this.isOpen.set(true);
  }

  close(): void {
    this.isOpen.set(false);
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
