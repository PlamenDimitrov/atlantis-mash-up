import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { StatProgress, StatProgressInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

// Stat Progress: stat values per hero class per level. Add and edit happen in a popup form.
@Component({
  selector: 'app-game-stat-progress',
  imports: [FormsModule],
  template: `
    <div class="row between" style="margin-bottom:10px">
      <div class="row">
        <h2 style="margin:0">Stat Progress</h2>
        <span class="tiny muted">{{ statProgress().length }} entries</span>
      </div>
      <button class="btn" id="addStatProgress" (click)="openNew()">+ Add entry</button>
    </div>

    @if (heroClasses().length) {
      <div class="row" style="margin-bottom:10px; gap:8px; flex-wrap:wrap">
        @for (cls of heroClasses(); track cls) {
          <button class="btn ghost" [class.active]="filterClass() === cls" (click)="setFilter(cls)">{{ cls }}</button>
        }
        <button class="btn ghost" [class.active]="!filterClass()" (click)="setFilter('')">All</button>
      </div>
    }

    <div class="card" style="padding:0 14px">
      <div class="table-wrap">
        <table class="data stack" id="statProgressTable">
          <thead><tr><th>Class</th><th>Level</th><th>Stat</th><th>Value</th><th>Hero</th><th></th></tr></thead>
          <tbody>
            @for (s of filteredProgress(); track s.id) {
              <tr [attr.data-stat]="s.id">
                <td data-label="Class">{{ s.heroClass || '–' }}</td>
                <td data-label="Level"><b>{{ s.level }}</b></td>
                <td data-label="Stat">{{ s.statName }}</td>
                <td data-label="Value">{{ s.statValue.toLocaleString() }}</td>
                <td data-label="Hero" class="small">{{ s.heroId ? 'Linked' : '–' }}</td>
                <td class="actions-cell">
                  <div class="row" style="justify-content:flex-end">
                    <button class="btn small ghost" (click)="edit(s)">Edit</button>
                    <button class="btn small danger" (click)="remove(s)">Delete</button>
                  </div>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="6" class="muted">No stat progress entries yet. Use "+ Add entry".</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editing() ? 'Edit stat progress' : 'New stat progress'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit stat progress' : 'New stat progress' }}</h2>
          <label class="field"><span class="lbl">Hero Class</span>
            <input type="text" [(ngModel)]="draft.heroClass" name="statClass" placeholder="e.g. Dark Wizard, Blade Knight" required></label>
          <div class="grid two">
            <label class="field"><span class="lbl">Level</span>
              <input type="number" min="1" max="9999" [(ngModel)]="draft.level" name="statLevel" required></label>
            <label class="field"><span class="lbl">Hero (optional)</span>
              <select [(ngModel)]="draft.heroId" name="statHero">
                <option [value]="null">None</option>
                @for (h of heroes(); track h.id) {
                  <option [value]="h.id">{{ h.name }} ({{ h.heroClass }})</option>
                }
              </select></label>
          </div>
          <div class="grid two">
            <label class="field"><span class="lbl">Stat Name</span>
              <input type="text" [(ngModel)]="draft.statName" name="statName" placeholder="e.g. Strength, Agility, Vitality, Energy, HP, Mana" required></label>
            <label class="field"><span class="lbl">Stat Value</span>
              <input type="number" min="0" max="1000000" [(ngModel)]="draft.statValue" name="statValue" required></label>
          </div>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn" id="saveStatProgress">{{ editing() ? 'Save' : 'Add' }}</button>
          </div>
        </form>
      </div>
    }
  `
})
export class GameStatProgressTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly heroes = signal<any[]>([]);
  readonly statProgress = signal<StatProgress[]>([]);
  readonly dialogOpen = signal(false);
  readonly editing = signal<StatProgress | null>(null);
  readonly filterClass = signal<string>('');
  readonly errors = signal<string[]>([]);
  draft: StatProgressInput = blank();

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      const [heroes, progress] = await Promise.all([
        this.store.heroes(gid),
        this.store.statProgress(gid)
      ]);
      this.heroes.set(heroes);
      this.statProgress.set(progress);
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  readonly heroClasses = computed(() => {
    const classes = new Set<string>();
    for (const s of this.statProgress()) {
      if (s.heroClass) classes.add(s.heroClass);
    }
    return Array.from(classes).sort();
  });

  readonly filteredProgress = computed(() => {
    const filter = this.filterClass();
    if (!filter) return this.statProgress();
    return this.statProgress().filter(s => s.heroClass === filter);
  });

  setFilter(cls: string): void {
    this.filterClass.set(cls);
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blank();
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(s: StatProgress): void {
    this.editing.set(s);
    this.draft = { heroId: s.heroId, heroClass: s.heroClass, level: s.level, statName: s.statName, statValue: s.statValue };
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
      if (current) await this.store.updateStatProgress(current.id, this.draft);
      else await this.store.createStatProgress(this.gameId(), this.draft);
      this.ui.toast(current ? 'Stat progress saved' : 'Stat progress added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(s: StatProgress): void {
    this.ui.confirm('Delete "' + s.statName + '" at level ' + s.level + '?', '', 'Delete', async () => {
      try {
        await this.store.deleteStatProgress(s.id);
        this.ui.toast('Deleted');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blank(): StatProgressInput {
  return { heroId: null, heroClass: '', level: 1, statName: '', statValue: 0 };
}