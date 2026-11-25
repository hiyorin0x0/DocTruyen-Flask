import { Component, HostListener, inject, signal } from '@angular/core';
import { Router, NavigationEnd } from '@angular/router';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
@Component({
  selector: 'app-root',
  templateUrl: './app.html',
  styleUrl: './app.scss',
  standalone: false,
})
export class App {
  isSidebarOpen = false;
  isReader = false;
  isAccount = false;
  readonly mobileTabIndex = signal(0);
  readonly routeKey = signal(0);
  private router = inject(Router);
  constructor() {
    this.router.events.pipe(takeUntilDestroyed()).subscribe((event) => {
      if (event instanceof NavigationEnd) {
        this.isSidebarOpen = false;
        const url = event.urlAfterRedirects;
        this.isReader = /^\/comic\/[^/]+\/[^/?]+/.test(url);
        this.isAccount =
          /^\/(?:account|login|oauth|(?:forgot|reset)-password|app\/(?:sign-in|sign-up|forgot-password))(?:[?/#]|$)/.test(
            url,
          );
        const path = url.split('?')[0].split('#')[0];
        if (path === '/' || path === '') this.mobileTabIndex.set(0);
        else if (path.startsWith('/genre') || path.startsWith('/trending') || path.startsWith('/search')) this.mobileTabIndex.set(1);
        else if (path.startsWith('/follow') || path.startsWith('/history') || path.startsWith('/library')) this.mobileTabIndex.set(2);
        else if (path.startsWith('/account') || path.startsWith('/login') || path.startsWith('/settings')) this.mobileTabIndex.set(3);
        this.routeKey.update((k) => k + 1);
      }
    });
  }
  toggleSidebar() {
    this.isSidebarOpen = !this.isSidebarOpen;
  }
  @HostListener('document:keydown.escape') closeDrawer() {
    this.isSidebarOpen = false;
  }
}
