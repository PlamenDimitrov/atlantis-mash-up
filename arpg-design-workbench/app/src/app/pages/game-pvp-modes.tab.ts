import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { PvpMode, PvpModeInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';
import { isHttpUrl } from '../shared/helpers';

// PvP modes of one game: which players a mode lets you attack, with the source it was checked against.
@Component({
  selector: 'app-game-pvp-modes',
  imports: [FormsModule],
  template: `
    <div class="row between" style="margin-bottom:10px">
      <div class="row">
        <h2 style="margin:0">PVP Modes</h2>
        <span class="tiny muted">{{ modes().length }} modes</span>
      </div>
      <button class="btn" id="addPvpMode" (click)="openNew()">+ Add mode</button>
    </div>

    <div class="card" style="padding:0 14px">
      <div class="table-wrap">
        <table class="data stack" id="pvpModesTable">
          <thead>
            <tr><th>Mode</th><th>Who can attack</th><th>Notes</th><th>Source</th><th></th></tr>
          </thead>
          <tbody>
            @for (m of modes(); track m.id) {
              <tr [attr.data-pvp]="m.id">
                <td data-label="Mode"><b>{{ m.name }}</b></td>
                <td data-label="Who can attack">{{ m.whoCanAttack || '–' }}</td>
                <td data-label="Notes" class="small">{{ m.description || '–' }}</td>
                <td data-label="Source" class="small">
                  @if (isHttpUrl(m.source)) {
                    <a [href]="m.source" target="_blank" rel="noopener">{{ shortSource(m.source) }}</a>
                  } @else {
                    {{ m.source || '–' }}
                  }
                </td>
                <td class="actions-cell">
                  <div class="row" style="justify-content:flex-end">
                    <button class="btn small ghost" (click)="edit(m)">Edit</button>
                    <button class="btn small danger" (click)="remove(m)">Delete</button>
                  </div>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="5" class="muted">No PvP modes yet. Use "+ Add mode".</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editing() ? 'Edit PvP mode' : 'New PvP mode'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit PvP mode' : 'New PvP mode' }}</h2>
          <label class="field"><span class="lbl">Mode</span>
            <input type="text" [(ngModel)]="draft.name" name="pvpName" placeholder="e.g. Peace" required></label>
          <label class="field"><span class="lbl">Who can attack</span>
            <input type="text" [(ngModel)]="draft.whoCanAttack" name="pvpWho" placeholder="e.g. Monsters and red players only"></label>
          <label class="field"><span class="lbl">Notes</span>
            <textarea [(ngModel)]="draft.description" name="pvpDesc" placeholder="How the mode works…"></textarea></label>
          <label class="field"><span class="lbl">Source</span>
            <input type="text" [(ngModel)]="draft.source" name="pvpSource" placeholder="URL or file the rule was checked in"></label>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn" id="savePvpMode">{{ editing() ? 'Save mode' : 'Add mode' }}</button>
          </div>
        </form>
      </div>
    }
  `
})
export class GamePvpModesTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly isHttpUrl = isHttpUrl;
  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly modes = signal<PvpMode[]>([]);
  readonly dialogOpen = signal(false);
  readonly editing = signal<PvpMode | null>(null);
  readonly errors = signal<string[]>([]);
  draft: PvpModeInput = blank();

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  shortSource(url: string): string {
    try { return new URL(url).hostname + new URL(url).pathname; } catch { return url; }
  }

  async load(gid: number): Promise<void> {
    try {
      this.modes.set(await this.store.pvpModes(gid));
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

  edit(m: PvpMode): void {
    this.editing.set(m);
    this.draft = { name: m.name, whoCanAttack: m.whoCanAttack, description: m.description, source: m.source };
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
      if (current) await this.store.updatePvpMode(current.id, this.draft);
      else await this.store.createPvpMode(this.gameId(), this.draft);
      this.ui.toast(current ? 'PvP mode saved' : 'PvP mode added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(m: PvpMode): void {
    this.ui.confirm('Delete "' + m.name + '"?', 'This removes the PvP mode from the game.', 'Delete', async () => {
      try {
        await this.store.deletePvpMode(m.id);
        this.ui.toast('Deleted "' + m.name + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blank(): PvpModeInput {
  return { name: '', whoCanAttack: '', description: '', source: '' };
}
