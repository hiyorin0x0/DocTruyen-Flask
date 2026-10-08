import { TestBed } from '@angular/core/testing';
import { provideHttpClient, HttpHeaders } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { BehaviorSubject } from 'rxjs';
import { MangaService } from './manga.service';
import { AuthService, User } from './auth.service';
import { OfflineService } from './offline.service';
describe('Account library synchronization', () => {
  let users: BehaviorSubject<User | null>;
  let service: MangaService;
  let http: HttpTestingController;
  let storage: Map<string, string>;
  beforeEach(() => {
    storage = new Map();
    vi.stubGlobal('localStorage', {
      getItem: (k: string) => storage.get(k) || null,
      setItem: (k: string, v: string) => storage.set(k, v),
      removeItem: (k: string) => storage.delete(k),
    });
    users = new BehaviorSubject<User | null>(null);
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: AuthService,
          useValue: {
            currentUser$: users.asObservable(),
            headers: new HttpHeaders({ Authorization: 'Bearer test-token' }),
          },
        },
        { provide: OfflineService, useValue: {} },
      ],
    });
    service = TestBed.inject(MangaService);
    http = TestBed.inject(HttpTestingController);
  });
  afterEach(() => {
    http.verify();
    vi.unstubAllGlobals();
  });
  it('keeps guest and account libraries separate and queues failed writes', async () => {
    service.toggleFollow('guest-manga');
    expect(service.isFollowed('guest-manga')).toBe(true);
    users.next({ id: 'user-a', email: 'a@example.test' });
    http.expectOne('/api/library').flush({ follows: ['server-manga'], history: [] });
    await Promise.resolve();
    expect(service.isFollowed('guest-manga')).toBe(false);
    expect(service.isFollowed('server-manga')).toBe(true);
    service.toggleFollow('new-manga');
    const request = http.expectOne('/api/library/follow/new-manga');
    expect(request.request.headers.get('Authorization')).toBe('Bearer test-token');
    expect(request.request.body).toEqual({ followed: true });
    request.flush({ message: 'Unavailable' }, { status: 503, statusText: 'Unavailable' });
    await Promise.resolve();
    expect(JSON.parse(storage.get('raiku_user-a_pending') || '[]')).toHaveLength(1);
    users.next(null);
    expect(service.isFollowed('guest-manga')).toBe(true);
    expect(service.isFollowed('server-manga')).toBe(false);
  });
  it('loads history from API with resume position', async () => {
    users.next({ id: 'user-a', email: 'a@example.test' });
    http
      .expectOne('/api/library')
      .flush({ follows: [], history: [{ mangaId: 'm', chapterId: 'c', page: 3 }] });
    await Promise.resolve();
    expect(service.lastRead('m')?.page).toBe(3);
  });
});
