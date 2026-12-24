import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import {
  GameSection,
  GameSectionInput,
  GameSummary,
  SectionBlock,
  WorkbenchStore
} from '../services/workbench.store';
import { UiService } from '../services/ui.service';

@Component({
  selector: 'app-game-overview',
  imports: [FormsModule, RouterLink],
  template: `
    <div class="ov-wrap">
      @if (summary(); as s) {
        <div class="card ov-hero">
          <div class="row between" style="align-items:flex-start; gap:14px">
            <div class="grow">
              <div class="row" style="gap:8px; margin-bottom:6px">
                <span class="ov-eyebrow">GAME COMMAND CENTER</span>
                @if (game()?.releaseYear) { <span class="badge">{{ game()?.releaseYear }}</span> }
              </div>
              <h2 style="margin:0 0 6px; font-size:20px">{{ game()?.name }}</h2>
              @if (s.stepsTotal > 0) {
                <div class="ov-prog-row">
                  <div class="bar ov-bar"><i [style.width.%]="progressPct()"></i></div>
                  <span class="match small">{{ progressPct() }}%</span>
                  <span class="tiny muted">({{ s.stepsDone }}/{{ s.stepsTotal }} roadmap steps · {{ s.roadmapDone }}/{{ s.roadmapTotal }} milestones)</span>
                </div>
              }
            </div>
            <div class="row">
              <a class="btn small ghost" [routerLink]="['/games', gameId(), 'roadmap']">Roadmap</a>
              <a class="btn small ghost" [routerLink]="['/games', gameId(), 'todos']">TODOs ({{ s.todosOpen }})</a>
              <button class="btn small" (click)="openNew()">+ Add section</button>
            </div>
          </div>

          <div class="ov-kpis">
            <a class="kpi" [routerLink]="['/games', gameId(), 'heroes']">
              <span class="kpi-val">{{ s.heroes }}</span><span class="kpi-lbl">Heroes</span>
            </a>
            <a class="kpi" [routerLink]="['/games', gameId(), 'items']">
              <span class="kpi-val">{{ s.items }}</span><span class="kpi-lbl">Items</span>
            </a>
            <a class="kpi" [routerLink]="['/games', gameId(), 'skills']">
              <span class="kpi-val">{{ s.skills }}</span><span class="kpi-lbl">Skills</span>
            </a>
            <a class="kpi" [routerLink]="['/games', gameId(), 'talent-tree']">
              <span class="kpi-val">{{ s.talentNodes }}</span><span class="kpi-lbl">Talent Nodes</span>
            </a>
            <a class="kpi kpi-warn" [routerLink]="['/games', gameId(), 'todos']">
              <span class="kpi-val">{{ s.questionsOpen }}</span><span class="kpi-lbl">Open Questions</span>
            </a>
            <a class="kpi kpi-accent" [routerLink]="['/games', gameId(), 'todos']">
              <span class="kpi-val">{{ s.todosOpen }}</span><span class="kpi-lbl">Open TODOs</span>
            </a>
            @if (s.bugsOpen > 0) {
              <a class="kpi kpi-danger" [routerLink]="['/games', gameId(), 'todos']">
                <span class="kpi-val">{{ s.bugsOpen }}</span><span class="kpi-lbl">Open Bugs</span>
              </a>
            }
          </div>
        </div>
      }

      @if (sections().length) {
        <div class="row between" style="gap:10px; margin:4px 0">
          <div class="row" style="gap:6px">
            <button class="pill" [class.active]="categoryFilter() === ''" (click)="categoryFilter.set('')">All ({{ sections().length }})</button>
            @for (cat of categories(); track cat) {
              <button class="pill" [class.active]="categoryFilter() === cat" (click)="categoryFilter.set(cat)">{{ cat }}</button>
            }
          </div>
          <div class="row" style="gap:6px">
            @for (st of statusChoices; track st.value) {
              <button class="pill small" [class.active]="statusFilter() === st.value" (click)="statusFilter.set(st.value)">{{ st.label }}</button>
            }
          </div>
        </div>

        <div class="ov-grid">
          @for (sec of filteredSections(); track sec.id) {
            <article class="card ov-card" [class]="'ov-card st-' + sec.status">
              <div class="row between" style="align-items:flex-start; gap:8px; margin-bottom:6px">
                <div>
                  <div class="row" style="gap:6px; margin-bottom:4px">
                    <span class="cat-tag">{{ sec.category }}</span>
                    <span class="st-pill" [class]="'st-pill ' + sec.status">{{ statusLabel(sec.status) }}</span>
                  </div>
                  <h3 style="margin:0; font-size:16px">{{ sec.title }}</h3>
                </div>
                <div class="row" style="gap:4px">
                  <button class="btn small ghost" (click)="edit(sec)">Edit</button>
                  <button class="btn small danger" (click)="remove(sec)">×</button>
                </div>
              </div>

              @if (sec.summary) {
                <p class="small muted" style="margin:0 0 10px">{{ sec.summary }}</p>
              }

              <div class="ov-blocks">
                @for (b of sec.content; track $index) {
                  @if (isString(b)) {
                    <div class="ov-line">• {{ b }}</div>
                  } @else {
                    @if (asBlock(b).label && asBlock(b).value) {
                      <div class="ov-kv">
                        <span class="ov-k">{{ asBlock(b).label }}</span>
                        <span class="ov-v">{{ asBlock(b).value }}</span>
                      </div>
                    }
                    @if (asBlock(b).items?.length) {
                      <div class="ov-list-block">
                        @if (asBlock(b).label && !asBlock(b).value) {
                          <div class="ov-subhead">{{ asBlock(b).label }}</div>
                        }
                        <ul class="ov-ul">
                          @for (it of asBlock(b).items!; track $index) {
                            <li>{{ it }}</li>
                          }
                        </ul>
                      </div>
                    }
                    @if (asBlock(b).table; as tbl) {
                      <div class="ov-tbl-wrap">
                        @if (asBlock(b).label) {
                          <div class="ov-subhead">{{ asBlock(b).label }}</div>
                        }
                        <table class="ov-tbl">
                          <thead><tr>@for (h of tbl.headers; track $index) { <th>{{ h }}</th> }</tr></thead>
                          <tbody>
                            @for (row of tbl.rows; track $index) {
                              <tr>@for (cell of row; track $index) { <td>{{ cell }}</td> }</tr>
                            }
                          </tbody>
                        </table>
                      </div>
                    }
                  }
                }
              </div>
            </article>
          } @empty {
            <div class="card muted">No sections match the selected filters.</div>
          }
        </div>
      } @else {
        <div class="card">
          <h3>Game Notes</h3>
          <p class="small muted" style="white-space:pre-wrap; margin:0">{{ game()?.notes || 'No overview sections yet. Click "+ Add section" to document architecture, hosting, story, or systems.' }}</p>
        </div>
      }
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit section' : 'New overview section' }}</h2>
          <div class="grid two">
            <label class="field"><span class="lbl">Category</span>
              <input type="text" [(ngModel)]="draft.category" name="secCat" placeholder="e.g. Architecture & Hosting" required></label>
            <label class="field"><span class="lbl">Status</span>
              <select [(ngModel)]="draft.status" name="secStatus">
                <option value="built">Built</option>
                <option value="in-progress">In Progress</option>
                <option value="decided">Decided</option>
                <option value="planned">Planned</option>
              </select></label>
          </div>
          <label class="field"><span class="lbl">Title</span>
            <input type="text" [(ngModel)]="draft.title" name="secTitle" required></label>
          <label class="field"><span class="lbl">Summary</span>
            <textarea [(ngModel)]="draft.summary" name="secSummary" rows="2"></textarea></label>
          <label class="field"><span class="lbl">Content (one bullet per line, or JSON blocks)</span>
            <textarea [(ngModel)]="draftContentText" name="secContent" rows="8"></textarea></label>
          <label class="field"><span class="lbl">Sort order</span>
            <input type="number" [(ngModel)]="draft.sortOrder" name="secOrder" min="0" max="10000"></label>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn">{{ editing() ? 'Save section' : 'Add section' }}</button>
          </div>
        </form>
      </div>
    }
  `,
  styles: `
    .ov-wrap { display: flex; flex-direction: column; gap: 14px; }
    .ov-hero { background: linear-gradient(135deg, var(--panel) 0%, var(--accent-soft) 100%); border-color: var(--line); }
    .ov-eyebrow { font-size: 11px; font-weight: 800; letter-spacing: .08em; color: var(--accent); }
    .ov-prog-row { display: flex; align-items: center; gap: 10px; margin-top: 6px; flex-wrap: wrap; }
    .ov-bar { width: 220px; max-width: 100%; height: 10px; }
    .ov-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(115px, 1fr)); gap: 8px; margin-top: 14px; }
    .kpi { display: flex; flex-direction: column; padding: 10px 12px; border-radius: 12px; background: var(--panel); border: 1px solid var(--line); color: var(--text); transition: border-color .15s, transform .15s; }
    .kpi:hover { border-color: var(--accent); transform: translateY(-1px); }
    .kpi-val { font-size: 20px; font-weight: 800; line-height: 1.1; font-variant-numeric: tabular-nums; }
    .kpi-lbl { font-size: 11px; color: var(--muted); margin-top: 3px; font-weight: 600; text-transform: uppercase; letter-spacing: .04em; }
    .kpi-warn .kpi-val { color: var(--rec); }
    .kpi-accent .kpi-val { color: var(--accent); }
    .kpi-danger .kpi-val { color: var(--high); }
    .pill { border: 1px solid var(--line); background: var(--panel); color: var(--muted); border-radius: 999px; padding: 5px 12px; font-size: 13px; font-weight: 600; cursor: pointer; }
    .pill.small { padding: 4px 10px; font-size: 12px; }
    .pill.active { background: var(--accent); border-color: var(--accent); color: var(--accent-ink); }
    .ov-grid { display: grid; grid-template-columns: 1fr; gap: 14px; }
    @media (min-width: 1080px) { .ov-grid { grid-template-columns: 1fr 1fr; } }
    .ov-card { display: flex; flex-direction: column; border-top: 3px solid var(--line); }
    .ov-card.st-built { border-top-color: var(--low); }
    .ov-card.st-in-progress { border-top-color: var(--accent); }
    .ov-card.st-decided { border-top-color: var(--rec); }
    .ov-card.st-planned { border-top-color: var(--med); }
    .cat-tag { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); }
    .st-pill { font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; }
    .st-pill.built { background: var(--low-soft); color: var(--low); }
    .st-pill.in-progress { background: var(--accent-soft); color: var(--accent); }
    .st-pill.decided { background: var(--rec-soft); color: var(--rec); }
    .st-pill.planned { background: var(--med-soft); color: var(--med); }
    .ov-blocks { display: flex; flex-direction: column; gap: 8px; }
    .ov-line { font-size: 13.5px; line-height: 1.45; }
    .ov-kv { display: flex; justify-content: space-between; gap: 12px; padding: 6px 10px; border-radius: 8px; background: var(--bg); font-size: 13px; }
    .ov-k { font-weight: 600; color: var(--muted); }
    .ov-v { font-weight: 600; text-align: right; }
    .ov-subhead { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); margin: 4px 0 4px; }
    .ov-ul { margin: 0; padding-left: 18px; font-size: 13.5px; line-height: 1.5; }
    .ov-ul li + li { margin-top: 3px; }
    .ov-tbl-wrap { overflow-x: auto; margin-top: 2px; }
    .ov-tbl { width: 100%; border-collapse: collapse; font-size: 12.5px; }
    .ov-tbl th, .ov-tbl td { text-align: left; padding: 5px 7px; border-bottom: 1px solid var(--line); }
    .ov-tbl th { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .03em; background: var(--bg); }
    .ov-tbl tr:last-child td { border-bottom: 0; }
  `
})
export class GameOverviewTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly game = computed(() => this.store.gameById(this.gameId()));
  readonly summary = signal<GameSummary | null>(null);
  readonly sections = signal<GameSection[]>([]);
  readonly categoryFilter = signal('');
  readonly statusFilter = signal('');
  readonly dialogOpen = signal(false);
  readonly editing = signal<GameSection | null>(null);
  readonly errors = signal<string[]>([]);
  draft: GameSectionInput = blankSection();
  draftContentText = '';

  readonly statusChoices = [
    { value: '', label: 'All states' },
    { value: 'built', label: 'Built' },
    { value: 'in-progress', label: 'In Progress' },
    { value: 'decided', label: 'Decided' },
    { value: 'planned', label: 'Planned' }
  ];

  readonly progressPct = computed(() => {
    const s = this.summary();
    if (!s || !s.stepsTotal) return 0;
    return Math.round((s.stepsDone / s.stepsTotal) * 100);
  });

  readonly categories = computed(() => {
    const seen = new Set<string>();
    const out: string[] = [];
    for (const s of this.sections()) {
      if (!seen.has(s.category)) { seen.add(s.category); out.push(s.category); }
    }
    return out;
  });

  readonly filteredSections = computed(() => {
    const cat = this.categoryFilter();
    const st = this.statusFilter();
    return this.sections().filter(s => (!cat || s.category === cat) && (!st || s.status === st));
  });

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      const [summary, sections] = await Promise.all([this.store.summary(gid), this.store.sections(gid)]);
      this.summary.set(summary);
      this.sections.set(sections);
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  isString(b: string | SectionBlock): boolean { return typeof b === 'string'; }
  asBlock(b: string | SectionBlock): SectionBlock { return b as SectionBlock; }

  statusLabel(st: string): string {
    return ({ built: 'Built', 'in-progress': 'In Progress', decided: 'Decided', planned: 'Planned' } as Record<string, string>)[st] ?? st;
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blankSection(this.sections().length * 10);
    this.draftContentText = '';
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(sec: GameSection): void {
    this.editing.set(sec);
    this.draft = { category: sec.category, title: sec.title, status: sec.status, summary: sec.summary, content: sec.content, sortOrder: sec.sortOrder };
    const allStrings = sec.content.every(x => typeof x === 'string');
    this.draftContentText = allStrings ? (sec.content as string[]).join('\n') : JSON.stringify(sec.content, null, 2);
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  close(): void {
    this.dialogOpen.set(false);
    this.editing.set(null);
    this.errors.set([]);
  }

  async save(): Promise<void> {
    let content: (string | SectionBlock)[] = [];
    const raw = this.draftContentText.trim();
    if (raw.startsWith('[')) {
      try { content = JSON.parse(raw); } catch { this.errors.set(['Content JSON is not valid.']); return; }
    } else if (raw) {
      content = raw.split('\n').map(x => x.trim()).filter(Boolean);
    }
    const payload: GameSectionInput = { ...this.draft, content };
    const current = this.editing();
    try {
      if (current) await this.store.updateSection(current.id, payload);
      else await this.store.createSection(this.gameId(), payload);
      this.ui.toast(current ? 'Section updated' : 'Section added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(sec: GameSection): void {
    this.ui.confirm('Delete "' + sec.title + '"?', 'This removes the section from the overview.', 'Delete', async () => {
      try {
        await this.store.deleteSection(sec.id);
        this.ui.toast('Deleted "' + sec.title + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blankSection(sortOrder = 0): GameSectionInput {
  return { category: 'Systems', title: '', status: 'planned', summary: '', content: [], sortOrder };
}
