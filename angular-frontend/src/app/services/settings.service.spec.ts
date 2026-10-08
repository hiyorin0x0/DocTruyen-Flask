import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { BehaviorSubject } from 'rxjs';
import { HttpHeaders } from '@angular/common/http';
import { SettingsService } from './settings.service';
import { AuthService } from './auth.service';

describe('Settings synchronization', () => {
  it('serializes rapid edits and keeps failed writes for retry', () => {
    const storage = new Map<string, string>();
    vi.stubGlobal('localStorage', {
      getItem: (k: string) => storage.get(k) || null,
      setItem: (k: string, v: string) => storage.set(k, v),
      removeItem: (k: string) => storage.delete(k),
    });
    const users = new BehaviorSubject<any>({ id: 'test-user' });
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: AuthService,
          useValue: { currentUser$: users, headers: new HttpHeaders(), isLoggedIn: () => true },
        },
      ],
    });
    const settings = TestBed.inject(SettingsService);
    const http = TestBed.inject(HttpTestingController);
    http.expectOne('/api/settings').flush({});
    settings.update({ mode: 'single' });
    const first = http.expectOne('/api/settings');
    settings.update({ mode: 'double' });
    http.expectNone('/api/settings');
    first.flush({});
    const last = http.expectOne('/api/settings');
    expect(last.request.body.mode).toBe('double');
    last.flush({}, { status: 503, statusText: 'Unavailable' });
    expect(localStorage.getItem('raiku_settings_test-user_dirty')).toBe('1');
    settings.save();
    http.expectOne('/api/settings').flush({});
    expect(localStorage.getItem('raiku_settings_test-user_dirty')).toBeNull();
    http.verify();
    vi.unstubAllGlobals();
  });
});
