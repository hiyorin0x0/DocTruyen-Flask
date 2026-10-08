import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, Router, convertToParamMap } from '@angular/router';
import { of, Subject } from 'rxjs';
import { AuthComponent } from './auth.component';
import { AuthService } from '../../services/auth.service';

describe('Optional authentication features', () => {
  function setup(path: string) {
    const capabilities = new Subject<{
      data: { id: string; enabled: boolean }[];
      password_reset: boolean;
    }>();
    const auth = {
      oauthProviders: () => capabilities,
      currentUser$: of(null),
      exchangeOAuth: vi.fn(() => of({})),
      forgotPassword: vi.fn(),
      resetPassword: vi.fn(),
    };
    const router = { url: path, navigate: vi.fn(() => Promise.resolve(true)) };
    TestBed.configureTestingModule({
      declarations: [AuthComponent],
      providers: [
        { provide: AuthService, useValue: auth },
        { provide: Router, useValue: router },
        {
          provide: ActivatedRoute,
          useValue: {
            url: of([]),
            queryParamMap: of(convertToParamMap({ ticket: 'test-ticket' })),
          },
        },
      ],
    });
    TestBed.overrideComponent(AuthComponent, { set: { template: '' } });
    const fixture = TestBed.createComponent(AuthComponent);
    fixture.detectChanges();
    return { fixture, auth, router, capabilities };
  }
  it('does not exchange OAuth tickets or send recovery requests when disabled', () => {
    const { fixture, auth, router, capabilities } = setup('/forgot-password');
    capabilities.next({ data: [], password_reset: false });
    expect(router.navigate).toHaveBeenCalledWith(['/account'], { replaceUrl: true });
    fixture.componentInstance.onSubmit();
    expect(auth.exchangeOAuth).not.toHaveBeenCalled();
    expect(auth.forgotPassword).not.toHaveBeenCalled();
    expect(auth.resetPassword).not.toHaveBeenCalled();
  });
  it('waits for enabled provider capabilities before exchanging a ticket', () => {
    const { auth, capabilities } = setup('/oauth?ticket=test-ticket');
    expect(auth.exchangeOAuth).not.toHaveBeenCalled();
    capabilities.next({ data: [{ id: 'google', enabled: true }], password_reset: false });
    expect(auth.exchangeOAuth).toHaveBeenCalledExactlyOnceWith('test-ticket');
  });
});
