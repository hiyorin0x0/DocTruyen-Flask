import { inject } from '@angular/core';
import { CanActivateFn, CanDeactivateFn, Router } from '@angular/router';
import { catchError, map, of } from 'rxjs';
import { AuthService } from '../../services/auth.service';
export const adminGuard: CanActivateFn = () => {
  const auth = inject(AuthService),
    router = inject(Router);
  if (!auth.token) return router.createUrlTree(['/account']);
  return auth.refreshUser().pipe(
    map((u) =>
      ['admin', 'editor'].includes(u.role || '') ? true : router.createUrlTree(['/account']),
    ),
    catchError(() => of(router.createUrlTree(['/account']))),
  );
};
export const leaveAdminGuard: CanDeactivateFn<{ busy(): boolean; hasUnsavedChanges(): boolean }> = (
  component,
) =>
  !component.busy() &&
  (!component.hasUnsavedChanges() ||
    window.confirm('Bạn có thay đổi chưa lưu. Rời trang và bỏ các thay đổi này?'));
