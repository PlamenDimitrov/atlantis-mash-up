import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Game, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';
import { fmtDate, isHttpUrl, statusClass } from '../shared/helpers';

// Details: name, link, platforms, year, status and notes. Also copy and delete the game.
@Component({
  selector: 'app-game-details',
  imports: [FormsModule],
  template: `
    @if (game(); as g) {
      <div class="page-head">
        <h2 style="margin:0 0 4px">Details</h2>
        <p class="small muted" style="margin:0">Last updated {{ fmt(g.lastUpdated) }}.</p>
      </div>

      <div class="card">
        <label class="field"><span class="lbl">Name</span>
          <input type="text" [(ngModel)]="draft.name" name="name"></label>
        <label class="field"><span class="lbl">Link</span>
          <input type="url" [(ngModel)]="draft.link" name="link" placeholder="https://…"></label>
        <label class="field"><span class="lbl">Platforms (comma separated)</span>
          <input type="text" [(ngModel)]="draft.platforms" name="platforms" placeholder="PC, Mobile, Console"></label>
        <div class="grid two">
          <label class="field"><span class="lbl">Release year</span>
            <input type="number" min="1970" max="2100" [(ngModel)]="draft.year" name="year"></label>
          <label class="field"><span class="lbl">Status</span>
            <select [(ngModel)]="draft.status" name="status">
              @for (st of statuses; track st) { <option [value]="st">{{ st }}</option> }
            </select></label>
        </div>
        <label class="field"><span class="lbl">Notes</span>
          <textarea [(ngModel)]="draft.notes" name="notes" style="min-height:140px"></textarea></label>

        @if (errors().length) {
          <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
        }
        <div class="row" style="justify-content:space-between;margin-top:6px">
          <div class="row">
            <button class="btn danger" (click)="remove(g)">Delete game</button>
            <button class="btn ghost" (click)="copy(g)">Copy game</button>
          </div>
          <div class="row">
            <button class="btn ghost" (click)="reset(g)">Discard</button>
            <button class="btn" id="saveDetails" (click)="save(g)">Save details</button>
          </div>
        </div>
      </div>
      <p class="tiny muted" style="margin-top:10px">Current status: <span class="badge" [class]="'badge ' + statusClass(g.status)">{{ g.status }}</span></p>
    }
  `
})
export class GameDetailsTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);
  private readonly router = inject(Router);

  readonly id = input<string>('');
  readonly statuses = this.store.statuses;
  readonly errors = signal<string[]>([]);
  readonly fmt = fmtDate;
  readonly statusClass = statusClass;
  draft = { name: '', link: '', platforms: '', year: null as number | null, status: '', notes: '' };

  readonly game = computed(() => this.store.gameById(Number(this.id())));

  constructor() {
    // A different game was opened (switcher or route): reload the form from that game.
    effect(() => {
      const g = this.game();
      if (g) untracked(() => this.reset(g, false));
    });
  }

  reset(g: Game, notify = true): void {
    this.draft = {
      name: g.name, link: g.link, platforms: g.platforms.join(', '), year: g.releaseYear,
      status: g.status, notes: g.notes || ''
    };
    this.errors.set([]);
    if (notify) this.ui.toast('Changes discarded');
  }

  async save(g: Game): Promise<void> {
    const errs: string[] = [];
    const name = this.draft.name.trim(), link = this.draft.link.trim();
    const year = this.draft.year === null || (this.draft.year as any) === '' ? null : Number(this.draft.year);
    if (!name) errs.push('Name is required.');
    if (link && !isHttpUrl(link)) errs.push('Link must start with http:// or https://');
    if (year !== null && !(Number.isInteger(year) && year >= 1970 && year <= 2100)) errs.push('Release year must be a whole year between 1970 and 2100.');
    this.errors.set(errs);
    if (errs.length) return;
    try {
      await this.store.updateGame(g.id, {
        name, link,
        platforms: this.draft.platforms.split(',').map(x => x.trim()).filter(Boolean),
        releaseYear: year, status: this.draft.status, notes: this.draft.notes
      });
      this.ui.toast('Details saved');
    } catch (e) {
      this.errors.set([(e as Error).message]);
    }
  }

  async copy(g: Game): Promise<void> {
    try {
      const copy = await this.store.copyGame(g.id);
      this.ui.toast('Copied as "' + copy.name + '"');
      this.router.navigate(['/games', copy.id, 'details']);
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  remove(g: Game): void {
    this.ui.confirm('Delete "' + g.name + '"?', 'This removes the game and all its heroes and items.', 'Delete', async () => {
      try {
        await this.store.deleteGame(g.id);
        this.ui.toast('Deleted "' + g.name + '"');
        this.router.navigate(['/games']);
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}
