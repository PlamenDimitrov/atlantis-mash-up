import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { GameEvent, GameEventInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

@Component({
  selector: 'app-game-events',
  imports: [FormsModule],
  template: `
    <div class="ev-wrap">
      <div class="row between" style="gap:10px; align-items:center">
        <div>
          <h2 style="margin:0">Events</h2>
          <span class="tiny muted">{{ rows().length }} of {{ events().length }} events · click any row to inspect or edit</span>
        </div>
        <button class="btn small" (click)="openNew()">+ Add event</button>
      </div>

      <div class="row" style="gap:8px">
        <input type="search" placeholder="Search events, descriptions or AI proposals…" aria-label="Search events" style="flex:1 1 220px"
          [ngModel]="query()" (ngModelChange)="query.set($event)">
        <select aria-label="Filter by status" style="flex:0 1 170px" [ngModel]="statusFilter()" (ngModelChange)="statusFilter.set($event)">
          <option value="">All statuses</option>
          <option value="to-be-discussed">To be discussed</option>
          <option value="planned">Planned</option>
          <option value="in-progress">In Progress</option>
          <option value="built">Built</option>
        </select>
      </div>

      <div class="card" style="padding:0 14px">
        <div class="table-wrap">
          <table class="data stack">
            <thead>
              <tr>
                <th>Event</th>
                <th>Status</th>
                <th>Schedule &amp; Players</th>
                <th>Description</th>
                <th>AI Proposal</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              @for (ev of rows(); track ev.id) {
                <tr class="clickable" (click)="edit(ev)">
                  <td data-label="Event"><b>{{ ev.name }}</b></td>
                  <td data-label="Status">
                    <span class="ev-st" [class]="'ev-st ' + ev.status">{{ statusLabel(ev.status) }}</span>
                  </td>
                  <td data-label="Schedule & Players" class="small">
                    @if (ev.schedule) { <div>{{ ev.schedule }}</div> }
                    @if (ev.players) { <div class="tiny muted">{{ ev.players }}</div> }
                    @if (!ev.schedule && !ev.players) { <span class="muted">–</span> }
                  </td>
                  <td data-label="Description" class="small">
                    <div class="ev-clip">{{ ev.description || 'To be discussed' }}</div>
                  </td>
                  <td data-label="AI Proposal" class="small">
                    @if (ev.aiProposal) {
                      <div class="ev-clip ev-ai">{{ ev.aiProposal }}</div>
                    } @else {
                      <span class="tiny muted">Empty</span>
                    }
                  </td>
                  <td class="actions-cell" (click)="$event.stopPropagation()">
                    <div class="row" style="justify-content:flex-end; gap:4px">
                      <button class="btn small ghost" (click)="edit(ev)">Edit</button>
                      <button class="btn small danger" (click)="remove(ev)">×</button>
                    </div>
                  </td>
                </tr>
              } @empty {
                <tr><td colspan="6" class="muted">{{ events().length ? 'No events match.' : 'No events yet. Click "+ Add event".' }}</td></tr>
              }
            </tbody>
          </table>
        </div>
      </div>
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form ev-modal" role="dialog" aria-modal="true"
          [attr.aria-label]="editing() ? 'Edit event' : 'New event'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit event' : 'New event' }}</h2>
          <div class="grid two">
            <label class="field"><span class="lbl">Event name</span>
              <input type="text" [(ngModel)]="draft.name" name="evName" placeholder="e.g. Arena EXP Event" required></label>
            <label class="field"><span class="lbl">Status</span>
              <select [(ngModel)]="draft.status" name="evStatus">
                <option value="to-be-discussed">To be discussed</option>
                <option value="planned">Planned</option>
                <option value="in-progress">In Progress</option>
                <option value="built">Built</option>
              </select></label>
          </div>
          <div class="grid two">
            <label class="field"><span class="lbl">Schedule / Timing</span>
              <input type="text" [(ngModel)]="draft.schedule" name="evSchedule" placeholder="e.g. Any time · 1:30 lobby · 10 min"></label>
            <label class="field"><span class="lbl">Players / Party</span>
              <input type="text" [(ngModel)]="draft.players" name="evPlayers" placeholder="e.g. 1–3 players (auto-party)"></label>
          </div>
          <label class="field"><span class="lbl">Description (design &amp; rules)</span>
            <textarea [(ngModel)]="draft.description" name="evDesc" rows="7" placeholder="How the event works, waves, rewards, rules…"></textarea></label>
          <div class="ev-ai-box">
            <div class="row between" style="margin-bottom:4px">
              <span class="tag rec">AI PROPOSAL</span>
              <span class="tiny muted">Ideas &amp; tuning from similar games</span>
            </div>
            <textarea [(ngModel)]="draft.aiProposal" name="evAi" rows="6" placeholder="AI suggestions, scaling formulas, anti-exploit rules…"></textarea>
          </div>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn">{{ editing() ? 'Save event' : 'Add event' }}</button>
          </div>
        </form>
      </div>
    }
  `,
  styles: `
    .ev-wrap { display: flex; flex-direction: column; gap: 12px; }
    .ev-st { font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px; white-space: nowrap; }
    .ev-st.to-be-discussed { background: var(--med-soft); color: var(--med); }
    .ev-st.planned { background: var(--rec-soft); color: var(--rec); }
    .ev-st.in-progress { background: var(--accent-soft); color: var(--accent); }
    .ev-st.built { background: var(--low-soft); color: var(--low); }
    .ev-clip { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; white-space: pre-line; max-width: 340px; }
    .ev-ai { color: var(--muted); }
    .ev-modal { max-width: 700px; }
    .ev-ai-box { margin-top: 10px; padding: 10px; border-radius: 12px; background: var(--bg); border-left: 4px solid var(--rec); }
  `
})
export class GameEventsTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly events = signal<GameEvent[]>([]);
  readonly query = signal('');
  readonly statusFilter = signal('');
  readonly dialogOpen = signal(false);
  readonly editing = signal<GameEvent | null>(null);
  readonly errors = signal<string[]>([]);
  draft: GameEventInput = blankEvent();

  readonly rows = computed(() => {
    const q = this.query().trim().toLowerCase();
    const st = this.statusFilter();
    return this.events().filter(ev => {
      if (st && ev.status !== st) return false;
      if (!q) return true;
      return [ev.name, ev.schedule, ev.players, ev.description, ev.aiProposal].join(' ').toLowerCase().includes(q);
    });
  });

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      this.events.set(await this.store.events(gid));
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  statusLabel(st: string): string {
    return ({ 'to-be-discussed': 'To be discussed', planned: 'Planned', 'in-progress': 'In Progress', built: 'Built' } as Record<string, string>)[st] ?? st;
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blankEvent();
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(ev: GameEvent): void {
    this.editing.set(ev);
    this.draft = {
      name: ev.name, schedule: ev.schedule, players: ev.players,
      status: ev.status, description: ev.description, aiProposal: ev.aiProposal
    };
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
      if (current) await this.store.updateEvent(current.id, this.draft);
      else await this.store.createEvent(this.gameId(), this.draft);
      this.ui.toast(current ? 'Event saved' : 'Event added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(ev: GameEvent): void {
    this.ui.confirm('Delete "' + ev.name + '"?', 'This removes the event from the game.', 'Delete', async () => {
      try {
        await this.store.deleteEvent(ev.id);
        this.ui.toast('Deleted "' + ev.name + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blankEvent(): GameEventInput {
  return { name: '', schedule: '', players: '', status: 'to-be-discussed', description: '', aiProposal: '' };
}
