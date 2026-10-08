import { Component, Input, Output, EventEmitter } from '@angular/core';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-sidebar',
  templateUrl: './sidebar.html',
  standalone: false,
})
export class Sidebar {
  constructor(public auth: AuthService) {}
  @Input() isOpen = false;
  @Output() closeSidebar = new EventEmitter<void>();
}
