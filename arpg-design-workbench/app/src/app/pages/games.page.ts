import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { Game, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';
import { fmtDate, isHttpUrl, statusClass } from '../shared/helpers';

// Games: a table of every reference game with add, edit (opens the game page) and delete.
@Component({
  selector: 'app-games',
  imports: [FormsModule, RouterLink],
  template: `
    <div class="page-head">
      <h1>Games</h1>
      <p class="muted small">Reference games to compare your design against. Tap Edit to open a game and its tabs.</p>
    </div>

    <div class="row between" style="margin-bottom:12px">
      <input type="search" class="grow" style="max-width:360px" placeholder="Search games" aria-label="Search games"
        [ngModel]="query()" (ngModelChange)="query.set($event)">
      <button class="btn" id="addGameBtn" (click)="toggleAdd()">{{ adding() ? 'Close' : '+ Add game' }}</button>
    </div>

    @if (adding()) {
      <div class="card" style="margin-bottom:12px">
        <h2>New game</h2>
        <div class="grid two">
          <label class="field"><span class="lbl">Name</span>
            <input type="text" [(ngModel)]="newName" name="newName" placeholder="Game name"></label>
          <label class="field"><span class="lbl">Link</span>
            <input type="url" [(ngModel)]="newLink" name="newLink" placeholder="https://… (optional)"></label>
        </div>
        @if (addErrors().length) {
          <div class="msg err"><ul>@for (e of addErrors(); track $index) { <li>{{ e }}</li> }</ul></div>
        }
        <p class="hint">New games start as "not researched" with empty dimensions. You can fill them in on the game page.</p>
        <div class="actions"><button class="btn" (click)="add()">Add game</button></div>
      </div>
    }

    <div class="card" style="padding:0 14px">
      <div class="table-wrap">
        <table class="data stack" id="gamesTable">
          <thead>
            <tr><th>Game</th><th>Status</th><th>Platforms</th><th>Year</th><th class="num">Match</th><th>Updated</th><th></th></tr>
          </thead>
          <tbody>
            @for (g of rows(); track g.id) {
              <tr [attr.data-game]="g.id">
                <td data-label="Game"><b>{{ g.name }}</b>
                  @if (g.status === 'researched') { <span class="badge real" style="margin-left:6px">Real data</span> }</td>
                <td data-label="Status"><span class="badge" [class]="'badge ' + statusClass(g.status)">{{ g.status }}</span></td>
                <td data-label="Platforms">{{ g.platforms.join(', ') || '–' }}</td>
                <td data-label="Year">{{ g.releaseYear ?? '–' }}</td>
                <td data-label="Match" class="num">{{ matchOf(g.id) }}</td>
                <td data-label="Updated" class="small muted">{{ fmt(g.lastUpdated) }}</td>
                <td class="actions-cell">
                  <div class="row" style="justify-content:flex-end">
                    <a class="btn small ghost" [routerLink]="['/games', g.id]">Edit</a>
                    <button class="btn small danger" (click)="remove(g)">Delete</button>
                  </div>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="7" class="muted">No games match "{{ query() }}".</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>
    <p class="tiny muted" style="margin-top:8px">{{ rows().length }} of {{ store.references().length }} games shown.</p>
  `
})
export class GamesPage {
  readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);
  private readonly router = inject(Router);

  readonly query = signal('');
  readonly adding = signal(false);
  readonly addErrors = signal<string[]>([]);
  newName = '';
  newLink = '';
  readonly statusClass = statusClass;
  readonly fmt = fmtDate;

  readonly rows = computed(() => {
    const q = this.query().trim().toLowerCase();
    return this.store.references().filter(g =>
      !q || [g.name, g.status, g.platforms.join(' ')].join(' ').toLowerCase().includes(q));
  });

  matchOf(id: string): string {
    const m = this.store.derived().ranking.find((x: any) => x.refId === id);
    return m && m.score !== null ? m.score + '%' : 'no scores';
  }

  toggleAdd(): void {
    this.adding.update(v => !v);
    this.addErrors.set([]);
  }

  add(): void {
    const errors: string[] = [];
    const name = this.newName.trim(), link = this.newLink.trim();
    if (!name) errors.push('Enter a game name.');
    if (!isHttpUrl(link)) errors.push('Link must start with http:// or https://');
    this.addErrors.set(errors);
    if (errors.length) return;
    const game: Game = this.store.addGame(name, link);
    this.newName = ''; this.newLink = '';
    this.adding.set(false);
    this.ui.toast('Added "' + name + '"');
    this.router.navigate(['/games', game.id, 'details']);
  }

  remove(g: Game): void {
    this.ui.confirm('Delete "' + g.name + '"?', 'This removes the game, its scores, notes and sourced facts from this workbench.', 'Delete', () => {
      this.store.deleteGame(g.id);
      this.ui.toast('Deleted "' + g.name + '"');
    });
  }
}
