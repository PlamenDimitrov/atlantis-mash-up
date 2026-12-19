import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { TypeEntry, TypeInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

// Types of one game (damage, armor, magic and other groups), shown as one card per group.
@Component({
  selector: 'app-game-types',
  imports: [FormsModule],
  template: `
    <div class="row between" style="margin-bottom:10px">
      <div class="row">
        <h2 style="margin:0">Types</h2>
        <span class="tiny muted">{{ entries().length }} entries in {{ groups().length }} groups</span>
      </div>
      <button class="btn" id="addType" (click)="openNew()">+ Add type</button>
    </div>

    @for (g of groups(); track g.name) {
      <section class="card" style="margin-bottom:12px">
        <h3>{{ g.name }}</h3>
        @for (t of g.items; track t.id) {
          <div class="item" [attr.data-type]="t.id">
            <div>
              <b>{{ t.name }}</b>
              <p class="small muted" style="margin:2px 0 0">{{ t.description || 'No description yet.' }}</p>
            </div>
            <div class="row" style="flex-wrap:nowrap">
              <button class="btn small ghost" (click)="edit(t)">Edit</button>
              <button class="btn small danger" (click)="remove(t)">Delete</button>
            </div>
          </div>
        }
      </section>
    } @empty {
      <div class="card muted">No types yet. Use "+ Add type".</div>
    }

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editing() ? 'Edit type' : 'New type'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit type' : 'New type' }}</h2>
          <label class="field"><span class="lbl">Group</span>
            <input type="text" list="typeGroups" [(ngModel)]="draft.group" name="typeGroup" placeholder="e.g. Damage Type" required>
            <datalist id="typeGroups">
              @for (g of groups(); track g.name) { <option [value]="g.name"></option> }
            </datalist></label>
          <label class="field"><span class="lbl">Name</span>
            <input type="text" [(ngModel)]="draft.name" name="typeName" placeholder="e.g. Physical" required></label>
          <label class="field"><span class="lbl">Description</span>
            <textarea [(ngModel)]="draft.description" name="typeDesc" placeholder="What this type means in the game…"></textarea></label>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn" id="saveType">{{ editing() ? 'Save type' : 'Add type' }}</button>
          </div>
        </form>
      </div>
    }
  `
})
export class GameTypesTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly entries = signal<TypeEntry[]>([]);
  readonly dialogOpen = signal(false);
  readonly editing = signal<TypeEntry | null>(null);
  readonly errors = signal<string[]>([]);
  draft: TypeInput = blank();

  // Groups in the order they first appear, each with its entries.
  readonly groups = computed(() => {
    const map = new Map<string, TypeEntry[]>();
    for (const e of this.entries()) {
      if (!map.has(e.group)) map.set(e.group, []);
      map.get(e.group)!.push(e);
    }
    return [...map.entries()].map(([name, items]) => ({ name, items }));
  });

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      this.entries.set(await this.store.types(gid));
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blank();
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(t: TypeEntry): void {
    this.editing.set(t);
    this.draft = { group: t.group, name: t.name, description: t.description };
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
    try {
      if (current) await this.store.updateType(current.id, this.draft);
      else await this.store.createType(this.gameId(), this.draft);
      this.ui.toast(current ? 'Type saved' : 'Type added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(t: TypeEntry): void {
    this.ui.confirm('Delete "' + t.name + '"?', 'This removes the type from the game.', 'Delete', async () => {
      try {
        await this.store.deleteType(t.id);
        this.ui.toast('Deleted "' + t.name + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blank(): TypeInput {
  return { group: '', name: '', description: '' };
}
