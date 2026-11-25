import { Component, Input, Output, EventEmitter } from '@angular/core';
import { AuthService } from '../../services/auth.service';
import { AiRecommenderService } from '../../shared/ai-recommender.component';

@Component({
  selector: 'app-sidebar',
  templateUrl: './sidebar.html',
  standalone: false,
})
export class Sidebar {
  constructor(
    public auth: AuthService,
    public ai: AiRecommenderService,
  ) {}
  @Input() isOpen = false;
  @Output() closeSidebar = new EventEmitter<void>();

  openAi(): void {
    this.closeSidebar.emit();
    this.ai.open();
  }
}
