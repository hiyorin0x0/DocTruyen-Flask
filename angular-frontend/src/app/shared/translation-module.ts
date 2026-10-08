import { NgModule } from '@angular/core';
import { TranslatePipe } from './translate.pipe';
import { ImageFallbackDirective } from './image-fallback.directive';

@NgModule({
  declarations: [TranslatePipe, ImageFallbackDirective],
  exports: [TranslatePipe, ImageFallbackDirective],
})
export class TranslationModule {}
