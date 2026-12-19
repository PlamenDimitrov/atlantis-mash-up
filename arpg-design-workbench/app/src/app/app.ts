import { Component, effect, inject, signal } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { WorkbenchStore } from './services/workbench.store';
import { UiService } from './services/ui.service';

const SIDEBAR_KEY = 'arpgwb.ui.sidebarCollapsed';

function readSidebarCollapsed(): boolean {
  try { return localStorage.getItem(SIDEBAR_KEY) === '1'; } catch { return false; }
}

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  host: { '[class.sidebar-collapsed]': 'sidebarCollapsed()' },
  template: `
    <header class="appbar">
      <a class="brand" routerLink="/games">ARPG <span>Design Workbench</span></a>
    </header>

    @if (loadError()) {
      <div class="banner danger">{{ loadError() }}</div>
    }

    <main class="page">
      <router-outlet />
    </main>

    <nav class="tabbar" aria-label="Main">
      <button type="button" class="rail-toggle" (click)="toggleSidebar()"
        [attr.aria-expanded]="!sidebarCollapsed()"
        [attr.aria-label]="sidebarCollapsed() ? 'Expand sidebar' : 'Collapse sidebar'"
        [attr.title]="sidebarCollapsed() ? 'Expand sidebar' : 'Collapse sidebar'">{{ sidebarCollapsed() ? '»' : '«' }}</button>
      @for (item of items; track item.path) {
        <a [routerLink]="item.path" routerLinkActive="active" [routerLinkActiveOptions]="{ exact: false }" [attr.title]="item.label">
          <span class="ico" aria-hidden="true">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </a>
      }
    </nav>

    @if (ui.toastMessage(); as msg) {
      <div class="toast" role="status">{{ msg }}</div>
    }

    @if (ui.confirmRequest(); as req) {
      <div class="sheet-backdrop" (click)="ui.answer(false)">
        <div class="sheet" role="dialog" aria-modal="true" [attr.aria-label]="req.title" (click)="$event.stopPropagation()">
          <h2>{{ req.title }}</h2>
          <p class="muted">{{ req.message }}</p>
          <div class="actions">
            <button class="btn ghost" (click)="ui.answer(false)">Cancel</button>
            <button class="btn danger" (click)="ui.answer(true)">{{ req.okLabel }}</button>
          </div>
        </div>
      </div>
    }
  `
})
export class App {
  readonly store = inject(WorkbenchStore);
  readonly ui = inject(UiService);
  readonly sidebarCollapsed = signal(readSidebarCollapsed());
  readonly loadError = signal('');
  readonly items = [
    { path: '/games', label: 'Games', icon: '▦' },
    { path: '/structure', label: 'Structure', icon: '☰' }
  ];

  constructor() {
    effect(() => {
      const collapsed = this.sidebarCollapsed();
      try { localStorage.setItem(SIDEBAR_KEY, collapsed ? '1' : '0'); } catch { /* storage unavailable */ }
    });
    this.store.refresh().catch(e => this.loadError.set((e as Error).message));
  }

  toggleSidebar(): void {
    this.sidebarCollapsed.update(v => !v);
  }
}
