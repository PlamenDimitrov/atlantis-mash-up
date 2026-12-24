import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { TodoItem, TodoItemInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

@Component({
  selector: 'app-game-todos',
  imports: [FormsModule],
  template: `
    <div class="td-wrap">
      <div class="card td-summary">
        <div class="row between" style="align-items:flex-start; gap:12px">
          <div>
            <span class="td-eyebrow">TODOS &amp; OPEN QUESTIONS</span>
            <h2 style="margin:4px 0 4px">What Needs a Decision or Implementation</h2>
            <p class="small muted" style="margin:0">Track items from <b>NEW</b> → <b>IN PROGRESS</b> → <b>DONE</b>, or record decisions on open questions.</p>
          </div>
          <button class="btn" (click)="openNew()">+ Add TODO / Question</button>
        </div>

        <div class="td-stats">
          <button class="td-stat" [class.active]="statusFilter() === 'in-progress' && !kindFilter()" (click)="quickFilter('', 'in-progress')">
            <span class="td-num acc">{{ inProgressCount() }}</span><span class="tiny muted">In Progress</span>
          </button>
          <button class="td-stat" [class.active]="statusFilter() === 'new' && !kindFilter()" (click)="quickFilter('', 'new')">
            <span class="td-num med">{{ newCount() }}</span><span class="tiny muted">New</span>
          </button>
          <button class="td-stat" [class.active]="kindFilter() === 'question' && statusFilter() === 'active'" (click)="quickFilter('question', 'active')">
            <span class="td-num rec">{{ activeQuestions() }}</span><span class="tiny muted">Open Questions</span>
          </button>
          <button class="td-stat" [class.active]="kindFilter() === 'bug' && statusFilter() === 'active'" (click)="quickFilter('bug', 'active')">
            <span class="td-num high">{{ activeBugs() }}</span><span class="tiny muted">Open Bugs</span>
          </button>
          <button class="td-stat" [class.active]="statusFilter() === 'done'" (click)="quickFilter('', 'done')">
            <span class="td-num low">{{ doneCount() }}</span><span class="tiny muted">Done / Decided</span>
          </button>
        </div>
      </div>

      <div class="row between" style="gap:10px">
        <div class="row" style="gap:6px">
          <button class="pill" [class.active]="kindFilter() === ''" (click)="kindFilter.set('')">All kinds</button>
          <button class="pill" [class.active]="kindFilter() === 'question'" (click)="kindFilter.set('question')">Questions</button>
          <button class="pill" [class.active]="kindFilter() === 'todo'" (click)="kindFilter.set('todo')">TODOs</button>
          <button class="pill" [class.active]="kindFilter() === 'bug'" (click)="kindFilter.set('bug')">Bugs</button>
        </div>
        <div class="row td-controls" style="gap:8px; flex:1 1 280px; justify-content:flex-end">
          <select aria-label="Filter by area" style="flex:1 1 130px; min-width:120px" [ngModel]="areaFilter()" (ngModelChange)="areaFilter.set($event)">
            <option value="">All areas</option>
            @for (a of areas(); track a) { <option [value]="a">{{ a }}</option> }
          </select>
          <select aria-label="Filter by status" style="flex:1 1 140px; min-width:125px" [ngModel]="statusFilter()" (ngModelChange)="statusFilter.set($event)">
            <option value="active">Active (New + In Progress)</option>
            <option value="new">NEW only</option>
            <option value="in-progress">IN PROGRESS only</option>
            <option value="done">DONE / Decided</option>
            <option value="">All statuses</option>
          </select>
          <input type="search" placeholder="Search…" aria-label="Search TODOs" style="flex:1 1 140px; min-width:120px"
            [ngModel]="query()" (ngModelChange)="query.set($event)">
        </div>
      </div>

      <div class="td-list">
        @for (t of filtered(); track t.id) {
          <article class="card td-card" [id]="'todo-' + t.id"
            [class]="'card td-card kind-' + t.kind + ' st-' + t.status + (focusedId() === t.id ? ' focused' : '')">
            <div class="td-row">
              <input type="checkbox" class="td-check" [checked]="t.status === 'done'" (change)="toggleDone(t)" [attr.aria-label]="'Mark ' + t.title + ' done'">
              <div class="grow">
                <div class="row" style="gap:6px; margin-bottom:4px">
                  <span class="tiny muted" style="font-weight:700">#{{ t.id }}</span>
                  <span class="st-badge" [class]="'st-badge ' + t.status">{{ statusLabel(t.status) }}</span>
                  <span class="kind-pill" [class]="'kind-pill ' + t.kind">{{ kindLabel(t.kind) }}</span>
                  <span class="sev" [class]="'sev ' + cap(t.priority)">{{ cap(t.priority) }}</span>
                  <span class="chip" style="padding:2px 8px; font-size:11.5px">{{ t.area }}</span>
                  @if (t.sourceDoc) { <code class="tiny muted">{{ t.sourceDoc }}</code> }
                </div>
                <div class="td-title">{{ t.title }}</div>
                @if (t.details) {
                  <p class="small muted" style="margin:4px 0 0; white-space:pre-line">{{ t.details }}</p>
                }
                @if (t.decision) {
                  <div class="td-decision"><b>Decision / Resolution:</b> {{ t.decision }}</div>
                }
                <div class="td-quick-st">
                  <button type="button" class="qst" [class.active]="t.status === 'new'" (click)="setStatus(t, 'new')">NEW</button>
                  <button type="button" class="qst qst-prog" [class.active]="t.status === 'in-progress'" (click)="setStatus(t, 'in-progress')">IN PROGRESS</button>
                  <button type="button" class="qst qst-done" [class.active]="t.status === 'done'" (click)="setStatus(t, 'done')">DONE</button>
                </div>
              </div>
              <div class="row" style="gap:4px">
                <button type="button" class="btn small ghost" (click)="copyLink(t)" title="Copy direct link to this TODO">
                  {{ copiedId() === t.id ? 'Copied!' : 'Copy link' }}
                </button>
                <button class="btn small ghost" (click)="edit(t)">{{ t.kind === 'question' ? 'Answer / Edit' : 'Edit' }}</button>
                <button class="btn small danger" (click)="remove(t)">×</button>
              </div>
            </div>
          </article>
        } @empty {
          <div class="card muted">No items match the current filters.</div>
        }
      </div>
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit item' : 'New TODO / Question' }}</h2>
          <div class="grid three">
            <label class="field"><span class="lbl">Kind</span>
              <select [(ngModel)]="draft.kind" name="tdKind">
                <option value="todo">TODO (Implement)</option>
                <option value="question">Open Question</option>
                <option value="bug">Bug</option>
              </select></label>
            <label class="field"><span class="lbl">Priority</span>
              <select [(ngModel)]="draft.priority" name="tdPrio">
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select></label>
            <label class="field"><span class="lbl">Status</span>
              <select [(ngModel)]="draft.status" name="tdStatus">
                <option value="new">NEW</option>
                <option value="in-progress">IN PROGRESS</option>
                <option value="done">DONE</option>
                <option value="decided">DECIDED</option>
              </select></label>
          </div>
          <div class="grid two">
            <label class="field"><span class="lbl">Area</span>
              <input type="text" [(ngModel)]="draft.area" name="tdArea" placeholder="e.g. Skills & Balance" required></label>
            <label class="field"><span class="lbl">Source doc (optional)</span>
              <input type="text" [(ngModel)]="draft.sourceDoc" name="tdSource" placeholder="e.g. architecture/game-mechanics/skills/README.md"></label>
          </div>
          <label class="field"><span class="lbl">Title</span>
            <input type="text" [(ngModel)]="draft.title" name="tdTitle" required></label>
          <label class="field"><span class="lbl">Details / Context</span>
            <textarea [(ngModel)]="draft.details" name="tdDetails" rows="4"></textarea></label>
          <label class="field"><span class="lbl">Decision / Answer</span>
            <textarea [(ngModel)]="draft.decision" name="tdDecision" rows="2" placeholder="Record your decision or resolution here…"></textarea></label>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn">{{ editing() ? 'Save' : 'Add' }}</button>
          </div>
        </form>
      </div>
    }
  `,
  styles: `
    .td-wrap { display: flex; flex-direction: column; gap: 14px; }
    .td-summary { background: linear-gradient(135deg, var(--panel) 0%, var(--rec-soft) 100%); }
    .td-eyebrow { font-size: 11px; font-weight: 800; letter-spacing: .08em; color: var(--rec); }
    .td-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(115px, 1fr)); gap: 8px; margin-top: 14px; }
    .td-stat { display: flex; flex-direction: column; align-items: flex-start; padding: 10px 12px; border-radius: 12px; background: var(--panel); border: 1px solid var(--line); cursor: pointer; font: inherit; color: var(--text); }
    .td-stat.active, .td-stat:hover { border-color: var(--accent); }
    .td-num { font-size: 22px; font-weight: 800; line-height: 1.1; font-variant-numeric: tabular-nums; }
    .td-num.rec { color: var(--rec); }
    .td-num.acc { color: var(--accent); }
    .td-num.med { color: var(--med); }
    .td-num.high { color: var(--high); }
    .td-num.low { color: var(--low); }
    .pill { border: 1px solid var(--line); background: var(--panel); color: var(--muted); border-radius: 999px; padding: 5px 12px; font-size: 13px; font-weight: 600; cursor: pointer; }
    .pill.active { background: var(--accent); border-color: var(--accent); color: var(--accent-ink); }
    .td-list { display: flex; flex-direction: column; gap: 10px; }
    .td-card { border-left: 4px solid var(--line); }
    .td-card.kind-question { border-left-color: var(--rec); }
    .td-card.kind-todo { border-left-color: var(--accent); }
    .td-card.kind-bug { border-left-color: var(--high); }
    .td-card.st-in-progress { border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent-soft); }
    .td-card.focused { outline: 2px solid var(--accent); outline-offset: 2px; }
    .td-card.st-done { opacity: .68; }
    .td-card.st-done .td-title { text-decoration: line-through; }
    .td-row { display: flex; align-items: flex-start; gap: 12px; }
    .td-check { margin-top: 4px; flex: 0 0 20px; cursor: pointer; }
    .td-title { font-weight: 700; font-size: 15px; }
    .st-badge { font-size: 10.5px; font-weight: 800; letter-spacing: .04em; padding: 2px 8px; border-radius: 6px; }
    .st-badge.new { background: var(--med-soft); color: var(--med); }
    .st-badge.in-progress { background: var(--accent); color: var(--accent-ink); }
    .st-badge.done { background: var(--low-soft); color: var(--low); }
    .st-badge.decided { background: var(--rec-soft); color: var(--rec); }
    .kind-pill { font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; }
    .kind-pill.question { background: var(--rec-soft); color: var(--rec); }
    .kind-pill.todo { background: var(--accent-soft); color: var(--accent); }
    .kind-pill.bug { background: var(--high-soft); color: var(--high); }
    .td-decision { margin-top: 8px; padding: 7px 10px; border-radius: 8px; background: var(--low-soft); color: var(--low); font-size: 13px; }
    .td-quick-st { display: inline-flex; gap: 4px; margin-top: 9px; padding: 2px; background: var(--bg); border: 1px solid var(--line); border-radius: 8px; }
    .qst { border: 0; background: transparent; color: var(--muted); font: inherit; font-size: 11px; font-weight: 800; letter-spacing: .03em; padding: 3px 8px; border-radius: 6px; cursor: pointer; }
    .qst:hover { color: var(--text); }
    .qst.active { background: var(--med-soft); color: var(--med); }
    .qst.qst-prog.active { background: var(--accent); color: var(--accent-ink); }
    .qst.qst-done.active { background: var(--low-soft); color: var(--low); }
  `
})
export class GameTodosTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);
  private readonly route = inject(ActivatedRoute);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly items = signal<TodoItem[]>([]);
  readonly kindFilter = signal('');
  readonly areaFilter = signal('');
  readonly statusFilter = signal('active');
  readonly query = signal('');
  readonly focusedId = signal<number | null>(null);
  readonly copiedId = signal<number | null>(null);
  readonly dialogOpen = signal(false);
  readonly editing = signal<TodoItem | null>(null);
  readonly errors = signal<string[]>([]);
  draft: TodoItemInput = blankTodo();

  readonly inProgressCount = computed(() => this.items().filter(t => t.status === 'in-progress').length);
  readonly newCount = computed(() => this.items().filter(t => t.status === 'new').length);
  readonly activeQuestions = computed(() => this.items().filter(t => t.kind === 'question' && (t.status === 'new' || t.status === 'in-progress')).length);
  readonly activeBugs = computed(() => this.items().filter(t => t.kind === 'bug' && (t.status === 'new' || t.status === 'in-progress')).length);
  readonly doneCount = computed(() => this.items().filter(t => t.status === 'done' || t.status === 'decided').length);

  readonly areas = computed(() => Array.from(new Set(this.items().map(t => t.area))).sort());

  readonly filtered = computed(() => {
    const k = this.kindFilter();
    const a = this.areaFilter();
    const st = this.statusFilter();
    const q = this.query().trim().toLowerCase();
    return this.items().filter(t => {
      if (k && t.kind !== k) return false;
      if (a && t.area !== a) return false;
      if (st === 'active') { if (t.status !== 'new' && t.status !== 'in-progress') return false; }
      else if (st === 'done') { if (t.status !== 'done' && t.status !== 'decided') return false; }
      else if (st && t.status !== st) return false;
      if (!q) return true;
      return [t.title, t.details, t.area, t.decision, t.sourceDoc].join(' ').toLowerCase().includes(q);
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
      const list = await this.store.todos(gid);
      this.items.set(list);
      const linked = Number(this.route.snapshot.queryParamMap.get('todo'));
      if (linked && list.some(t => t.id === linked)) {
        const hit = list.find(t => t.id === linked)!;
        if (hit.status === 'done' || hit.status === 'decided') this.statusFilter.set('');
        this.focusedId.set(linked);
        setTimeout(() => document.getElementById('todo-' + linked)?.scrollIntoView({ behavior: 'smooth', block: 'center' }), 50);
      }
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  async copyLink(t: TodoItem): Promise<void> {
    const url = `${window.location.origin}/#/games/${this.gameId()}/todos?todo=${t.id}`;
    try {
      await navigator.clipboard.writeText(url);
      this.copiedId.set(t.id);
      this.ui.toast(`Copied link for TODO #${t.id}`);
      setTimeout(() => { if (this.copiedId() === t.id) this.copiedId.set(null); }, 1500);
    } catch {
      this.ui.toast(url);
    }
  }

  quickFilter(kind: string, status: string): void {
    this.kindFilter.set(kind);
    this.statusFilter.set(status);
  }

  kindLabel(k: string): string {
    return ({ question: 'Open Question', todo: 'TODO', bug: 'Bug' } as Record<string, string>)[k] ?? k;
  }

  statusLabel(st: string): string {
    return ({ new: 'NEW', 'in-progress': 'IN PROGRESS', done: 'DONE', decided: 'DECIDED' } as Record<string, string>)[st] ?? st.toUpperCase();
  }

  cap(s: string): string { return s ? s[0].toUpperCase() + s.slice(1) : ''; }

  async setStatus(t: TodoItem, status: TodoItem['status']): Promise<void> {
    if (t.status === status) return;
    const payload: TodoItemInput = {
      kind: t.kind, area: t.area, title: t.title, details: t.details,
      priority: t.priority, status, decision: t.decision, sourceDoc: t.sourceDoc
    };
    try {
      const updated = await this.store.updateTodo(t.id, payload);
      this.items.update(arr => arr.map(x => x.id === updated.id ? updated : x));
      this.ui.toast('Marked ' + this.statusLabel(status));
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  toggleDone(t: TodoItem): Promise<void> {
    return this.setStatus(t, t.status === 'done' ? 'new' : 'done');
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blankTodo();
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(t: TodoItem): void {
    this.editing.set(t);
    this.draft = {
      kind: t.kind, area: t.area, title: t.title, details: t.details,
      priority: t.priority, status: t.status, decision: t.decision, sourceDoc: t.sourceDoc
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
    const payload: TodoItemInput = { ...this.draft };
    if (payload.decision.trim() && payload.status === 'new' && payload.kind === 'question') {
      payload.status = 'decided';
    }
    try {
      if (current) await this.store.updateTodo(current.id, payload);
      else await this.store.createTodo(this.gameId(), payload);
      this.ui.toast(current ? 'Saved' : 'Added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(t: TodoItem): void {
    this.ui.confirm('Delete "' + t.title + '"?', 'This removes the item from TODOs.', 'Delete', async () => {
      try {
        await this.store.deleteTodo(t.id);
        this.ui.toast('Deleted');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blankTodo(): TodoItemInput {
  return { kind: 'todo', area: 'Skills & Balance', title: '', details: '', priority: 'medium', status: 'new', decision: '', sourceDoc: '' };
}
