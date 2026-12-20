import { Component, computed, inject, input } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { filter, map } from 'rxjs';
import { WorkbenchStore } from '../services/workbench.store';
import { statusClass } from '../shared/helpers';

// One game with its tabs. Switching game keeps this page and changes the id input,
// so every tab reloads for the new game.
@Component({
  selector: 'app-game-detail',
  imports: [RouterLink, RouterLinkActive, RouterOutlet],
  template: `
    @if (game(); as g) {
      <a class="back" routerLink="/games">‹ Games</a>
      <div class="page-head">
        <h1>{{ g.name }}</h1>
        <div class="row">
          <span class="badge" [class]="'badge ' + statusClass(g.status)">{{ g.status }}</span>
          <span class="tiny muted">{{ g.platforms.join(', ') || 'platform unknown' }}</span>
        </div>
      </div>

      <div class="card">
        <label class="field" style="margin:0">
          <span class="lbl">Switch game</span>
          <select aria-label="Switch game" (change)="switchTo($any($event.target).value)">
            @for (r of store.games(); track r.id) {
              <option [value]="r.id" [selected]="r.id === g.id">{{ r.name }}</option>
            }
          </select>
        </label>
      </div>

      <nav class="subtabs" aria-label="Game sections">
        @for (t of tabs; track t.path) {
          <a [routerLink]="['/games', g.id, t.path]" routerLinkActive="active">{{ t.label }}</a>
        }
      </nav>

      <router-outlet />
    } @else if (store.loaded()) {
      <div class="msg err">No game with id "{{ id() }}".</div>
      <a routerLink="/games">Back to Games</a>
    } @else {
      <p class="muted">Loading…</p>
    }
  `
})
export class GameDetailPage {
  readonly store = inject(WorkbenchStore);
  private readonly router = inject(Router);

  // Bound from the :id route parameter.
  readonly id = input<string>('');
  readonly statusClass = statusClass;

  readonly tabs = [
    { path: 'heroes', label: 'Heroes' },
    { path: 'items', label: 'Items' },
    { path: 'skills', label: 'Skills' },
    { path: 'types', label: 'Types' },
    { path: 'pvp-modes', label: 'PVP Modes' },
    { path: 'stat-progress', label: 'Stats Progress' },
    { path: 'talent-tree', label: 'Talent Tree' },
    { path: 'quests', label: 'Quests' },
    { path: 'pots', label: 'Pots' },
    { path: 'currency-system', label: 'Currency System' },
    { path: 'daily-engagement', label: 'Daily Engagement' },
    { path: 'details', label: 'Details' }
  ];

  readonly game = computed(() => this.store.gameById(Number(this.id())));

  // Path below the game id (e.g. ['items']), kept so a game switch lands on the same tab.
  private readonly subPath = toSignal(
    this.router.events.pipe(
      filter(e => e instanceof NavigationEnd),
      map(() => this.router.url.split(/[?#]/)[0].split('/').filter(Boolean).slice(2))
    ),
    { initialValue: [] as string[] }
  );

  switchTo(gameId: string): void {
    this.router.navigate(['/games', gameId, ...this.subPath()]);
  }
}
