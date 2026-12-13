import { Component, EventEmitter, inject, Input, Output, signal } from '@angular/core';
import { RouterModule } from '@angular/router';
import { ThemeService } from 'spacesuite-learning-path-vis-lib';

import { CommonModule } from '@angular/common';
import { AuthService } from '../../services/auth.service';
@Component({
  selector: 'app-header',
  imports: [CommonModule, RouterModule],
  templateUrl: './header-component.html',
  styleUrl: './header-component.css',
})
export class HeaderComponent {
  readonly themeService = inject(ThemeService);

  private authService = inject(AuthService);
  currentUser$ = this.authService.currentUser$;

  @Input() navExpanded: boolean = false;

  @Output() eventToggleNav = new EventEmitter<void>();

  showUserMenu = false;

  customHex = signal('#a78bfa');

  onColorInput(event: Event) {
    const hex = (event.target as HTMLInputElement).value;
    this.customHex.set(hex);
    this.themeService.setCustom({ accentColor: hex });
  }

  isDarkMode(): boolean {
    return this.themeService.colorMode() == 'dark';
  }

  toggleDarkMode() {
    this.themeService.toggleColorMode();
  }

  toggleNav() {
    this.eventToggleNav.emit();
  }

  getUserInitials(full_name: string): string {
    if (!full_name) return 'U';
    const names = full_name.split(' ');
    if (names.length >= 2) {
      let clean_names = '';
      names.forEach((n) => {
        if (n.trim().length > 0) {
          clean_names += n[0].toUpperCase();
        }
      });
      return clean_names.substring(0, 2);
    }

    return full_name.substring(0, 2).toUpperCase();
  }

  logout() {
    this.closeUserMenu();
    this.authService.logout();
  }

  toggleUserMenu(): void {
    this.showUserMenu = !this.showUserMenu;
  }

  closeUserMenu(): void {
    this.showUserMenu = false;
  }
}
