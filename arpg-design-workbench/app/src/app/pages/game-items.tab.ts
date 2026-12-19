import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Hero, Item, ItemInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

// Items of one game, one page at a time: search by name, options or description, filter by hero,
// Previous/Next. Add and edit happen in a popup form.
@Component({
  selector: 'app-game-items',
  imports: [FormsModule],
  template: `
    <div class="row between" style="margin-bottom:10px">
      <div class="row">
        <h2 style="margin:0">Items</h2>
        <span class="tiny muted">{{ total() }} items</span>
      </div>
      <button class="btn" id="addItem" (click)="openNew()">+ Add item</button>
    </div>

    <div class="row" style="margin-bottom:12px; flex-wrap:wrap; gap:8px">
      <input type="search" class="grow" style="max-width:360px" placeholder="Search name, options or description" aria-label="Search items"
        [ngModel]="query()" (ngModelChange)="onSearch($event)">
      <select aria-label="Filter by hero" [ngModel]="heroFilter()" (ngModelChange)="onHero($event)">
        <option value="">All heroes</option>
        <option value="none">No hero</option>
        @for (h of heroes(); track h.id) { <option [value]="h.id">{{ h.name }}</option> }
      </select>
      <select aria-label="Items per page" [ngModel]="size()" (ngModelChange)="onSize($event)">
        <option [ngValue]="25">25 per page</option>
        <option [ngValue]="50">50 per page</option>
        <option [ngValue]="100">100 per page</option>
        <option [ngValue]="200">200 per page</option>
      </select>
    </div>

    <div class="card" style="padding:0 14px">
      <div class="table-wrap">
        <table class="data stack" id="itemsTable">
          <thead><tr><th>Name</th><th>Hero</th><th class="num">Damage</th><th>Options</th><th></th></tr></thead>
          <tbody>
            @for (it of items(); track it.id) {
              <tr [attr.data-item]="it.id">
                <td data-label="Name"><b>{{ it.name }}</b>
                  @if (it.description) { <div class="small muted">{{ it.description }}</div> }</td>
                <td data-label="Hero">{{ it.heroName || '–' }}</td>
                <td data-label="Damage" class="num">{{ it.dmgMin }}–{{ it.dmgMax }}</td>
                <td data-label="Options" class="small" style="white-space:pre-line">{{ it.options || '–' }}</td>
                <td class="actions-cell">
                  <div class="row" style="justify-content:flex-end">
                    <button class="btn small ghost" (click)="edit(it)">Edit</button>
                    <button class="btn small danger" (click)="remove(it)">Delete</button>
                  </div>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="5" class="muted">{{ loading() ? 'Loading…' : (query() || heroFilter() ? 'No items match.' : 'No items yet. Use "+ Add item".') }}</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>

    <div class="row between" style="margin-top:10px; flex-wrap:wrap; gap:8px">
      <span class="tiny muted">{{ rangeText() }}</span>
      <div class="row">
        <button class="btn small ghost" type="button" (click)="go(page() - 1)" [disabled]="page() === 0">‹ Previous</button>
        <span class="tiny muted">Page {{ page() + 1 }} of {{ pageCount() }}</span>
        <button class="btn small ghost" type="button" (click)="go(page() + 1)" [disabled]="page() + 1 >= pageCount()">Next ›</button>
      </div>
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editing() ? 'Edit item' : 'New item'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit item' : 'New item' }}</h2>
          <label class="field"><span class="lbl">Name</span>
            <input type="text" [(ngModel)]="draft.name" name="itemName" placeholder="e.g. Ember Blade" required></label>
          <div class="grid two">
            <label class="field"><span class="lbl">Hero (class)</span>
              <select [(ngModel)]="draft.heroId" name="itemHero">
                <option [ngValue]="null">No hero</option>
                @for (h of heroes(); track h.id) { <option [ngValue]="h.id">{{ h.name }}{{ h.heroClass ? ' · ' + h.heroClass : '' }}</option> }
              </select></label>
            <div></div>
            <label class="field"><span class="lbl">Damage min</span>
              <input type="number" min="0" step="1" [(ngModel)]="draft.dmgMin" name="itemDmgMin"></label>
            <label class="field"><span class="lbl">Damage max</span>
              <input type="number" min="0" step="1" [(ngModel)]="draft.dmgMax" name="itemDmgMax"></label>
          </div>
          <label class="field"><span class="lbl">Options (one per line)</span>
            <textarea [(ngModel)]="draft.options" name="itemOptions" placeholder="+10% crit&#10;+15 strength"></textarea></label>
          <label class="field"><span class="lbl">Description</span>
            <textarea [(ngModel)]="draft.description" name="itemDesc" placeholder="What the item is and does…"></textarea></label>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn" id="saveItem">{{ editing() ? 'Save item' : 'Add item' }}</button>
          </div>
        </form>
      </div>
    }
  `
})
export class GameItemsTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly heroes = signal<Hero[]>([]);
  readonly items = signal<Item[]>([]);
  readonly total = signal(0);
  readonly page = signal(0);
  readonly size = signal(50);
  readonly query = signal('');
  readonly heroFilter = signal('');
  readonly loading = signal(false);
  readonly pageCount = computed(() => Math.max(1, Math.ceil(this.total() / this.size())));
  readonly rangeText = computed(() => {
    if (!this.total()) return '';
    const from = this.page() * this.size() + 1;
    const to = Math.min(this.total(), from + this.items().length - 1);
    return `Showing ${from.toLocaleString()}–${to.toLocaleString()} of ${this.total().toLocaleString()}`;
  });

  readonly dialogOpen = signal(false);
  readonly editing = signal<Item | null>(null);
  readonly errors = signal<string[]>([]);
  draft: ItemDraft = blank();
  private searchTimer: ReturnType<typeof setTimeout> | undefined;
  private requestSeq = 0;

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => {
        this.close();
        this.page.set(0);
        this.query.set('');
        this.heroFilter.set('');
        this.loadHeroes(gid);
        this.reload();
      });
    });
  }

  private async loadHeroes(gid: number): Promise<void> {
    try {
      this.heroes.set(await this.store.heroes(gid));
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  // Loads the current page. A slow older request never overwrites a newer one.
  async reload(): Promise<void> {
    const seq = ++this.requestSeq;
    this.loading.set(true);
    try {
      const res = await this.store.itemsPage(this.gameId(), {
        q: this.query(), hero: this.heroFilter(), page: this.page(), size: this.size()
      });
      if (seq !== this.requestSeq) return;
      // The page may be past the end after a delete or a new search: step back to the last page.
      if (res.items.length === 0 && res.total > 0 && this.page() > 0) {
        this.page.set(Math.max(0, Math.ceil(res.total / this.size()) - 1));
        return this.reload();
      }
      this.total.set(res.total);
      this.items.set(res.items);
    } catch (e) {
      if (seq === this.requestSeq) this.ui.toast((e as Error).message);
    } finally {
      if (seq === this.requestSeq) this.loading.set(false);
    }
  }

  onSearch(text: string): void {
    this.query.set(text);
    this.page.set(0);
    clearTimeout(this.searchTimer);
    this.searchTimer = setTimeout(() => this.reload(), 250);
  }

  onHero(value: string): void {
    this.heroFilter.set(value);
    this.page.set(0);
    this.reload();
  }

  onSize(value: number): void {
    this.size.set(Number(value));
    this.page.set(0);
    this.reload();
  }

  go(page: number): void {
    if (page < 0 || page >= this.pageCount()) return;
    this.page.set(page);
    this.reload();
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blank();
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(it: Item): void {
    this.editing.set(it);
    this.draft = { name: it.name, heroId: it.heroId, description: it.description, dmgMin: it.dmgMin, dmgMax: it.dmgMax, options: it.options };
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  close(): void {
    this.dialogOpen.set(false);
    this.editing.set(null);
    this.errors.set([]);
  }

  async save(): Promise<void> {
    const current = this.editing();
    const payload: ItemInput = {
      name: this.draft.name,
      heroId: this.draft.heroId,
      description: this.draft.description,
      dmgMin: Number(this.draft.dmgMin) || 0,
      dmgMax: Number(this.draft.dmgMax) || 0,
      options: this.draft.options
    };
    try {
      if (current) await this.store.updateItem(current.id, payload);
      else await this.store.createItem(this.gameId(), payload);
      this.ui.toast(current ? 'Item saved' : 'Item added');
      this.close();
      await this.reload();
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(it: Item): void {
    this.ui.confirm('Delete "' + it.name + '"?', 'This removes the item from the game.', 'Delete', async () => {
      try {
        await this.store.deleteItem(it.id);
        this.ui.toast('Deleted "' + it.name + '"');
        await this.reload();
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

interface ItemDraft {
  name: string; heroId: number | null; description: string; dmgMin: number | null; dmgMax: number | null; options: string;
}

function blank(): ItemDraft {
  return { name: '', heroId: null, description: '', dmgMin: 0, dmgMax: 0, options: '' };
}
