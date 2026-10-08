import { TestBed } from '@angular/core/testing';
import { signal } from '@angular/core';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { TranslationService } from './translation.service';
import { SettingsService } from './settings.service';

describe('Locale changes', () => {
  it('updates UI labels and clears translations when returning to Vietnamese', () => {
    const value = signal({ locale: 'en' });
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        { provide: SettingsService, useValue: { value } },
      ],
    });
    const service = TestBed.inject(TranslationService);
    const http = TestBed.inject(HttpTestingController);
    TestBed.tick();
    http.expectOne('/i18n/vi-VN.json').flush({ setting: 'Cài đặt' });
    http.expectOne('/i18n/en-US.json').flush({ setting: 'Settings' });
    http.expectOne('/i18n/port.json').flush({ en: { 'Đang tải trang': 'Downloading page' } });
    expect(service.text('Cài đặt')).toBe('Settings');
    expect(service.text('Đang tải trang 3/5')).toBe('Downloading page 3/5');
    expect(service.text('Manga title')).toBe('Manga title');
    value.set({ locale: 'vi' });
    TestBed.tick();
    expect(service.text('Cài đặt')).toBe('Cài đặt');
    http.verify();
  });
});
