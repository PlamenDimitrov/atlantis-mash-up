import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Hero, HeroInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

// Heroes of one game: name, class, description and primary attribute. Add and edit happen in a popup form.
@Component({
  selector: 'app-game-heroes',
  imports: [FormsModule],
  template: `
    <div class="row between" style="margin-bottom:10px">
      <div class="row">
        <h2 style="margin:0">Heroes</h2>
        <span class="tiny muted">{{ heroes().length }} heroes</span>
      </div>
      <button class="btn" id="addHero" (click)="openNew()">+ Add hero</button>
    </div>

    <div class="card" style="padding:0 14px">
      <div class="table-wrap">
        <table class="data stack" id="heroesTable">
          <thead><tr><th>Name</th><th>Class</th><th>Primary</th><th>Description</th><th></th></tr></thead>
          <tbody>
            @for (h of heroes(); track h.id) {
              <tr [attr.data-hero]="h.id">
                <td data-label="Name"><b>{{ h.name }}</b></td>
                <td data-label="Class">{{ h.heroClass || '–' }}</td>
                <td data-label="Primary"><span class="badge">{{ h.primaryAttribute }}</span></td>
                <td data-label="Description" class="small">{{ h.description || '–' }}</td>
                <td class="actions-cell">
                  <div class="row" style="justify-content:flex-end">
                    <button class="btn small ghost" (click)="edit(h)">Edit</button>
                    <button class="btn small danger" (click)="remove(h)">Delete</button>
                  </div>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="5" class="muted">No heroes yet. Use "+ Add hero".</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editing() ? 'Edit hero' : 'New hero'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit hero' : 'New hero' }}</h2>
          <label class="field"><span class="lbl">Name</span>
            <input type="text" [(ngModel)]="draft.name" name="heroName" placeholder="e.g. Blade Dancer" required></label>
          <div class="grid two">
            <label class="field"><span class="lbl">Class</span>
              <input type="text" [(ngModel)]="draft.heroClass" name="heroClass" placeholder="e.g. Warrior"></label>
            <label class="field"><span class="lbl">Primary attribute</span>
              <select [(ngModel)]="draft.primaryAttribute" name="heroAttr">
                @for (a of attributes; track a) { <option [value]="a">{{ a }}</option> }
              </select></label>
          </div>
          <label class="field"><span class="lbl">Description</span>
            <textarea [(ngModel)]="draft.description" name="heroDesc" placeholder="Role, playstyle, lore…"></textarea></label>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn" id="saveHero">{{ editing() ? 'Save hero' : 'Add hero' }}</button>
          </div>
        </form>
      </div>
    }
  `
})
export class GameHeroesTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly attributes = this.store.attributes;
  readonly heroes = signal<Hero[]>([]);
  readonly dialogOpen = signal(false);
  readonly editing = signal<Hero | null>(null);
  readonly errors = signal<string[]>([]);
  draft: HeroInput = blank();

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      this.heroes.set(await this.store.heroes(gid));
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

  edit(h: Hero): void {
    this.editing.set(h);
    this.draft = { name: h.name, heroClass: h.heroClass, description: h.description, primaryAttribute: h.primaryAttribute };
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
      if (current) await this.store.updateHero(current.id, this.draft);
      else await this.store.createHero(this.gameId(), this.draft);
      this.ui.toast(current ? 'Hero saved' : 'Hero added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(h: Hero): void {
    this.ui.confirm('Delete "' + h.name + '"?', 'Items that belong to this hero stay in the game but lose their hero.', 'Delete', async () => {
      try {
        await this.store.deleteHero(h.id);
        this.ui.toast('Deleted "' + h.name + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blank(): HeroInput {
  return { name: '', heroClass: '', description: '', primaryAttribute: 'STR' };
}
