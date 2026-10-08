import { Component, HostListener, inject } from '@angular/core';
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
  private router = inject(Router);
  constructor() {
    this.router.events.pipe(takeUntilDestroyed()).subscribe((event) => {
      if (event instanceof NavigationEnd) {
        this.isSidebarOpen = false;
        this.isReader = /^\/comic\/[^/]+\/[^/?]+/.test(event.urlAfterRedirects);
        this.isAccount =
          /^\/(?:account|login|oauth|(?:forgot|reset)-password|app\/(?:sign-in|sign-up|forgot-password))(?:[?/#]|$)/.test(
            event.urlAfterRedirects,
          );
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
