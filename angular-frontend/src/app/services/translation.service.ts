import { Injectable, effect, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { forkJoin } from 'rxjs';
import { SettingsService } from './settings.service';
@Injectable({ providedIn: 'root' })
export class TranslationService {
  private dictionary = signal<Record<string, string>>({});
  private ordered = computed(() =>
    Object.keys(this.dictionary()).sort((a, b) => b.length - a.length),
  );
  constructor(
    private http: HttpClient,
    private settings: SettingsService,
  ) {
    effect((onCleanup) => {
      const locale = this.settings.value().locale;
      if (locale === 'vi') {
        this.dictionary.set({});
        return;
      }
      const code = { en: 'en-US', ja: 'ja-JP', zh: 'zh-CN' }[locale];
      const sub = forkJoin({
        vi: this.http.get<Record<string, string>>('/i18n/vi-VN.json'),
        target: this.http.get<Record<string, string>>('/i18n/' + code + '.json'),
        extra: this.http.get<Record<string, Record<string, string>>>('/i18n/port.json'),
      }).subscribe({
        next: ({ vi, target, extra }) =>
          this.dictionary.set(
            Object.fromEntries(
              Object.entries(vi)
                .filter(([k, v]) => typeof v === 'string' && typeof target[k] === 'string')
                .map(([k, v]) => [v.trim(), target[k]])
                .concat(Object.entries(extra[locale] || {})),
            ),
          ),
        error: () => this.dictionary.set({}),
      });
      onCleanup(() => sub.unsubscribe());
    });
  }
  text(value: string | null | undefined): string {
    if (value == null) return '';
    const raw = String(value);
    const trimmed = raw.trim();
    const dict = this.dictionary();
    if (dict[trimmed]) return dict[trimmed];
    const clean = trimmed
      .replace(/^[↓⚙▷♥♡★↳‹·\s]+|[›↗·\s]+$/g, '')
      .replace(/ /g, '')
      .trim();
    if (clean && dict[clean]) return raw.replace(clean, dict[clean]);
    for (const key of this.ordered()) {
      if (key.length > 8 && trimmed.startsWith(key + ' '))
        return dict[key] + trimmed.slice(key.length);
    }
    return raw;
  }
}
