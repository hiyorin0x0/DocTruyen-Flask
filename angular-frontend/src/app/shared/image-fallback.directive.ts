import { Directive, ElementRef, HostListener } from '@angular/core';
@Directive({ selector: 'img[appImageFallback]', standalone: false })
export class ImageFallbackDirective {
  constructor(private element: ElementRef<HTMLImageElement>) {}
  @HostListener('error') onError(): void {
    const image = this.element.nativeElement;
    if (!image.src.endsWith('/assets/not_found.svg')) {
      image.src = '/assets/not_found.svg';
      image.style.objectFit = 'contain';
    }
  }
}
