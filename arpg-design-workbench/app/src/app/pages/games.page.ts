import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Game, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';
import { fmtDate, isHttpUrl, statusClass } from '../shared/helpers';

// Games: a table of every reference game with add, copy, delete. Click a row to open the game.
@Component({
  selector: 'app-games',
  imports: [FormsModule],
  template: `
    <div class="page-head">
      <h1>Games</h1>
      <p class="muted small">Reference games. Tap a row to open a game and its heroes and items.</p>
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
        <div class="actions"><button class="btn" (click)="add()">Add game</button></div>
      </div>
    }

    <div class="card" style="padding:0 14px">
      <div class="table-wrap">
        <table class="data stack" id="gamesTable">
          <thead>
            <tr><th>Game</th><th>Status</th><th>Platforms</th><th>Year</th><th>Updated</th><th></th></tr>
          </thead>
          <tbody>
            @for (g of rows(); track g.id) {
              <tr class="clickable" [attr.data-game]="g.id" tabindex="0" (click)="open(g)" (keydown.enter)="open(g)">
                <td data-label="Game"><b>{{ g.name }}</b></td>
                <td data-label="Status"><span class="badge" [class]="'badge ' + statusClass(g.status)">{{ g.status }}</span></td>
                <td data-label="Platforms">{{ g.platforms.join(', ') || '–' }}</td>
                <td data-label="Year">{{ g.releaseYear ?? '–' }}</td>
                <td data-label="Updated" class="small muted">{{ fmt(g.lastUpdated) }}</td>
                <td class="actions-cell">
                  <div class="row" style="justify-content:flex-end">
                    <button class="btn small ghost" (click)="$event.stopPropagation(); copy(g)">Copy</button>
                    <button class="btn small danger" (click)="$event.stopPropagation(); remove(g)">Delete</button>
                  </div>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="6" class="muted">{{ store.loaded() ? 'No games match "' + query() + '".' : 'Loading games…' }}</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>
    <p class="tiny muted" style="margin-top:8px">{{ rows().length }} of {{ store.games().length }} games shown.</p>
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
    return this.store.games().filter(g =>
      !q || [g.name, g.status, g.platforms.join(' ')].join(' ').toLowerCase().includes(q));
  });

  open(g: Game): void {
    this.router.navigate(['/games', g.id]);
  }

  toggleAdd(): void {
    this.adding.update(v => !v);
    this.addErrors.set([]);
  }

  async add(): Promise<void> {
    const errors: string[] = [];
    const name = this.newName.trim(), link = this.newLink.trim();
    if (!name) errors.push('Enter a game name.');
    if (link && !isHttpUrl(link)) errors.push('Link must start with http:// or https://');
    this.addErrors.set(errors);
    if (errors.length) return;
    try {
      const game = await this.store.addGame({ name, link, platforms: [], releaseYear: null, status: 'not researched', notes: '' });
      this.newName = ''; this.newLink = '';
      this.adding.set(false);
      this.ui.toast('Added "' + name + '"');
      this.router.navigate(['/games', game.id, 'details']);
    } catch (e) {
      this.addErrors.set([(e as Error).message]);
    }
  }

  async copy(g: Game): Promise<void> {
    try {
      const copy = await this.store.copyGame(g.id);
      this.ui.toast('Copied as "' + copy.name + '"');
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  remove(g: Game): void {
    this.ui.confirm('Delete "' + g.name + '"?', 'This removes the game and all its heroes and items.', 'Delete', async () => {
      try {
        await this.store.deleteGame(g.id);
        this.ui.toast('Deleted "' + g.name + '"');
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}
