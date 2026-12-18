import { Component, computed, inject, input } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterLink, RouterOutlet } from '@angular/router';
import { filter, map } from 'rxjs';
import { WorkbenchStore } from '../services/workbench.store';
import { statusClass } from '../shared/helpers';

// One game with its tabs. Switching game keeps this page and changes the id input,
// so every tab reloads for the new game.
@Component({
  selector: 'app-game-detail',
  imports: [RouterLink, RouterOutlet],
  template: `
    @if (game(); as g) {
      <a class="back" routerLink="/games">‹ Games</a>
      <div class="page-head">
        <h1>{{ g.name }}</h1>
        <div class="row">
          <span class="badge" [class]="'badge ' + statusClass(g.status)">{{ g.status }}</span>
          @if (g.status === 'researched') { <span class="badge real">Real data</span> }
          <span class="tiny muted">{{ g.platforms.join(', ') || 'platform unknown' }}</span>
        </div>
      </div>

      <div class="card">
        <label class="field" style="margin:0">
          <span class="lbl">Switch game</span>
          <select aria-label="Switch game" (change)="switchTo($any($event.target).value)">
            @for (r of store.references(); track r.id) {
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
    } @else {
      <div class="msg err">No game with id "{{ id() }}".</div>
      <a routerLink="/games">Back to Games</a>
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
    { path: 'upgrades', label: 'Upgrade System' },
    { path: 'potions', label: 'Potions' },
    { path: 'scores', label: 'Scores' },
    { path: 'details', label: 'Details' }
  ];

  readonly game = computed(() => this.store.references().find(r => r.id === this.id()));

  // Path below the game id (e.g. ['heroes', 'facts']), kept so a game switch lands on the same tab and sub-tab.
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
