import { of } from 'rxjs';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { AppModule } from './app-module';
import { App } from './app';
import { AuthService } from './services/auth.service';
describe('Raiku shell', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AppModule],
      providers: [
        provideHttpClient(),
        provideRouter([]),
        {
          provide: AuthService,
          useValue: { isLoggedIn: () => false, currentUser: null, currentUser$: of(null) },
        },
      ],
    }).compileComponents();
  });
  it('keeps the closed drawer out of keyboard navigation', () => {
    const fixture = TestBed.createComponent(App);
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.drawer').hasAttribute('inert')).toBe(true);
    fixture.nativeElement.querySelector('button[title="Mở menu"]').click();
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.drawer').hasAttribute('inert')).toBe(false);
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.drawer').hasAttribute('inert')).toBe(true);
  });
  it('shows only reader navigation on chapter routes', () => {
    const fixture = TestBed.createComponent(App);
    fixture.componentInstance.isReader = true;
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('app-header')).toBeNull();
    expect(fixture.nativeElement.querySelector('.mobile-tabs')).toBeNull();
    expect(fixture.nativeElement.querySelector('.reader-content')).not.toBeNull();
  });
});
