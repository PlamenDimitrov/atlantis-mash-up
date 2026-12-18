import { Component, inject } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { WorkbenchStore } from './services/workbench.store';
import { UiService } from './services/ui.service';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <header class="appbar">
      <a class="brand" routerLink="/summary">ARPG <span>Design Workbench</span></a>
    </header>

    @if (!store.storageOk()) {
      <div class="banner danger">Browser storage is unavailable, so edits will not be saved.</div>
    }

    <main class="page">
      <router-outlet />
    </main>

    <nav class="tabbar" aria-label="Main">
      @for (item of items; track item.path) {
        <a [routerLink]="item.path" routerLinkActive="active" [routerLinkActiveOptions]="{ exact: false }">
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
  readonly items = [
    { path: '/summary', label: 'Summary', icon: '◎' },
    { path: '/games', label: 'Games', icon: '▦' },
    { path: '/my-game', label: 'My Game', icon: '★' },
    { path: '/rules', label: 'Rules', icon: '⚖' },
    { path: '/prompt', label: 'Prompt', icon: '✎' },
    { path: '/data', label: 'Data', icon: '⇅' }
  ];
}
