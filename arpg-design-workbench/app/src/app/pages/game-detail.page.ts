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
      <div class="gd-top">
        <div class="gd-title-row">
          <a class="back gd-back" routerLink="/games">‹ Games</a>
          <h1 class="gd-title">{{ g.name }}</h1>
          <span class="badge" [class]="'badge ' + statusClass(g.status)">{{ g.status }}</span>
          <span class="tiny muted gd-plat">{{ g.platforms.join(', ') || 'platform unknown' }}</span>
        </div>

        <label class="gd-switch">
          <span class="tiny muted">Switch</span>
          <select aria-label="Switch game" (change)="switchTo($any($event.target).value)">
            @for (r of store.games(); track r.id) {
              <option [value]="r.id" [selected]="r.id === g.id">{{ r.name }}</option>
            }
          </select>
        </label>
      </div>

      <nav class="subtabs wrap" aria-label="Game sections">
        @for (t of tabs; track t.path) {
          <a [routerLink]="['/games', g.id, t.path]" routerLinkActive="active" [class.primary-tab]="t.primary">{{ t.label }}</a>
        }
      </nav>

      <router-outlet />
    } @else if (store.loaded()) {
      <div class="msg err">No game with id "{{ id() }}".</div>
      <a routerLink="/games">Back to Games</a>
    } @else {
      <p class="muted">Loading…</p>
    }
  `,
  styles: `
    .gd-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px; margin-bottom: 10px; }
    .gd-title-row { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; min-width: 0; }
    .gd-back { min-height: 28px; font-weight: 600; }
    .gd-title { margin: 0; font-size: 19px; line-height: 1.2; }
    .gd-switch { display: inline-flex; align-items: center; gap: 6px; margin: 0; flex: 0 1 220px; }
    .gd-switch select { min-height: 34px; padding: 4px 10px; font-size: 13px; border-radius: 10px; }
    @media (max-width: 640px) {
      .gd-switch { flex: 1 1 100%; }
      .gd-plat { display: none; }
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
    { path: 'overview', label: 'Overview', primary: true },
    { path: 'roadmap', label: 'Roadmap', primary: true },
    { path: 'todos', label: 'TODOs', primary: true },
    { path: 'heroes', label: 'Heroes', primary: false },
    { path: 'items', label: 'Items', primary: false },
    { path: 'skills', label: 'Skills', primary: false },
    { path: 'types', label: 'Types', primary: false },
    { path: 'pvp-modes', label: 'PVP Modes', primary: false },
    { path: 'stat-progress', label: 'Stats', primary: false },
    { path: 'talent-tree', label: 'Talent Tree', primary: false },
    { path: 'quests', label: 'Quests', primary: false },
    { path: 'pots', label: 'Pots', primary: false },
    { path: 'currency-system', label: 'Currency', primary: false },
    { path: 'economy', label: 'Economy', primary: false },
    { path: 'guild', label: 'Guild', primary: false },
    { path: 'events', label: 'Events', primary: false },
    { path: 'leaderboard', label: 'Leaderboard', primary: false },
    { path: 'daily-weekly-targets', label: 'Daily/Weekly', primary: false },
    { path: 'daily-engagement', label: 'Daily', primary: false },
    { path: 'details', label: 'Details', primary: false }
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
