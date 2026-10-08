import { Component, OnInit, ChangeDetectorRef, DestroyRef } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { AuthService } from '../../services/auth.service';
@Component({
  selector: 'app-auth',
  standalone: false,
  templateUrl: './auth.component.html',
  styleUrl: './auth.component.scss',
})
export class AuthComponent implements OnInit {
  gender: boolean | null = null;
  email = '';
  password = '';
  fullName = '';
  avatar = '';
  birthday = '';
  currentPassword = '';
  newPassword = '';
  confirmPassword = '';
  providers: { id: string; enabled: boolean }[] = [];
  recoveryEnabled = false;
  showPassword = false;
  back() {
    this.router.navigate(['/']);
  }
  mode: 'login' | 'register' | 'forgot' | 'reset' = 'login';
  token = '';
  private pendingTicket = '';
  loading = false;
  message = '';
  isError = false;
  constructor(
    public authService: AuthService,
    private route: ActivatedRoute,
    private router: Router,
    private cdr: ChangeDetectorRef,
    private destroyRef: DestroyRef,
  ) {}
  ngOnInit() {
    this.authService
      .oauthProviders()
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (r) => {
          this.providers = r.data.filter((p) => p.enabled);
          this.recoveryEnabled = r.password_reset;
          const path = this.router.url.split('?')[0];
          if (
            (!this.recoveryEnabled && /(?:forgot|reset)-password/.test(path)) ||
            (!this.providers.length && /oauth/.test(path))
          ) {
            this.router.navigate(['/account'], { replaceUrl: true });
          } else {
            this.exchangePendingTicket();
          }
          this.cdr.detectChanges();
        },
        error: () => {},
      });
    this.route.url.pipe(takeUntilDestroyed(this.destroyRef)).subscribe((parts) => {
      const path = this.router.url.split('?')[0];
      this.mode = path.includes('reset-password')
        ? 'reset'
        : path.includes('forgot-password')
          ? 'forgot'
          : path.includes('sign-up')
            ? 'register'
            : 'login';
    });
    this.route.queryParamMap.pipe(takeUntilDestroyed(this.destroyRef)).subscribe((p) => {
      this.token = p.get('token') || '';
      if (p.get('oauth_error')) {
        this.isError = true;
        this.message =
          p.get('oauth_error') === 'email_exists'
            ? 'Email đã có tài khoản. Vui lòng đăng nhập bằng mật khẩu.'
            : 'Đăng nhập ngoài đã bị hủy.';
      }
      this.pendingTicket = p.get('ticket') || '';
      this.exchangePendingTicket();
    });
    this.authService.currentUser$.pipe(takeUntilDestroyed(this.destroyRef)).subscribe((u) => {
      this.fullName = u?.full_name || '';
      this.avatar = u?.avatar_url || '';
      this.birthday = u?.birthday || '';
      this.gender = u?.genre ?? null;
      this.cdr.markForCheck();
    });
  }
  private exchangePendingTicket() {
    if (!this.providers.length || !this.pendingTicket || this.loading) return;
    const ticket = this.pendingTicket;
    this.pendingTicket = '';
    this.loading = true;
    this.authService
      .exchangeOAuth(ticket)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: () => {
          this.loading = false;
          this.router.navigate(['/account'], { replaceUrl: true });
        },
        error: (e) => this.fail(e),
      });
  }
  setMode(mode: 'login' | 'register' | 'forgot') {
    if (mode === 'forgot' && !this.recoveryEnabled) return;
    this.mode = mode;
    this.password = '';
    this.confirmPassword = '';
    this.message = '';
  }
  onSubmit() {
    if (this.loading) return;
    if ((this.mode === 'forgot' || this.mode === 'reset') && !this.recoveryEnabled) return;
    this.loading = true;
    this.message = '';
    if (
      (this.mode === 'register' || this.mode === 'reset') &&
      this.password !== this.confirmPassword
    ) {
      this.fail({ error: { message: 'Hai mật khẩu chưa trùng nhau' } });
      return;
    }
    const request =
      this.mode === 'login'
        ? this.authService.login(this.email, this.password)
        : this.mode === 'register'
          ? this.authService.register(this.email, this.password, this.fullName)
          : this.mode === 'forgot'
            ? this.authService.forgotPassword(this.email)
            : this.authService.resetPassword(this.token, this.password);
    request.subscribe({
      next: (r) => {
        this.loading = false;
        this.isError = false;
        this.message = (r as any).message || 'Đăng nhập thành công';
        this.password = '';
        this.confirmPassword = '';
        if (this.mode === 'register' || this.mode === 'reset') this.mode = 'login';
        this.cdr.detectChanges();
      },
      error: (e) => this.fail(e),
    });
  }
  saveProfile() {
    this.loading = true;
    this.authService
      .updateProfile({
        full_name: this.fullName,
        avatar_url: this.avatar,
        birthday: this.birthday,
        genre: this.gender,
      })
      .subscribe({ next: () => this.success('Đã lưu hồ sơ'), error: (e) => this.fail(e) });
  }
  changePassword() {
    if (this.newPassword !== this.confirmPassword) {
      this.fail({ error: { message: 'Hai mật khẩu chưa trùng nhau' } });
      return;
    }
    this.loading = true;
    this.authService.changePassword(this.currentPassword, this.newPassword).subscribe({
      next: () => {
        this.currentPassword = '';
        this.newPassword = '';
        this.confirmPassword = '';
        this.success('Đã đổi mật khẩu');
      },
      error: (e) => this.fail(e),
    });
  }
  success(message: string) {
    this.loading = false;
    this.isError = false;
    this.message = message;
    this.cdr.detectChanges();
  }
  fail(e: any) {
    this.loading = false;
    this.isError = true;
    this.message =
      e.error?.message || e.error?.msg || 'Không thể thực hiện. Kiểm tra kết nối và thử lại.';
    this.cdr.detectChanges();
  }
  onLogout() {
    this.authService.logout();
    this.message = 'Đã đăng xuất';
    this.password = '';
    this.confirmPassword = '';
    this.mode = 'login';
  }
}
