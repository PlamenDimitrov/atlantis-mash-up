import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RoadmapItem, RoadmapItemInput, RoadmapStep, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

interface PhaseGroup {
  phase: string;
  phaseOrder: number;
  items: RoadmapItem[];
  stepsDone: number;
  stepsTotal: number;
  pct: number;
}

@Component({
  selector: 'app-game-roadmap',
  imports: [FormsModule],
  template: `
    <div class="rm-wrap">
      <div class="card rm-banner">
        <div class="row between" style="align-items:flex-start; gap:12px">
          <div class="grow">
            <span class="rm-eyebrow">VISION &amp; ROADMAP TRACKER</span>
            <h2 style="margin:4px 0 6px">From Prototype to Full Launch</h2>
            <div class="row" style="gap:10px; align-items:center">
              <div class="bar" style="width:260px; max-width:100%; height:10px">
                <i [style.width.%]="overallPct()"></i>
              </div>
              <span class="match">{{ overallPct() }}%</span>
              <span class="small muted">{{ totalStepsDone() }} / {{ totalSteps() }} steps ticked · {{ doneMilestones() }} / {{ items().length }} milestones done</span>
            </div>
          </div>
          <button class="btn" (click)="openNew()">+ Add milestone</button>
        </div>

        @if (phases().length) {
          <div class="rm-phase-strip">
            @for (p of phases(); track p.phase) {
              <div class="rm-pchip" [class.done]="p.pct === 100">
                <div class="row between" style="gap:6px">
                  <span class="tiny" style="font-weight:700">{{ p.phase }}</span>
                  <span class="tiny match">{{ p.pct }}%</span>
                </div>
                <div class="bar" style="height:5px; margin-top:4px"><i [style.width.%]="p.pct"></i></div>
              </div>
            }
          </div>
        }
      </div>

      <div class="row between" style="gap:10px">
        <div class="row" style="gap:6px">
          <button class="pill" [class.active]="statusFilter() === ''" (click)="statusFilter.set('')">All ({{ items().length }})</button>
          <button class="pill" [class.active]="statusFilter() === 'done'" (click)="statusFilter.set('done')">Done</button>
          <button class="pill" [class.active]="statusFilter() === 'in-progress'" (click)="statusFilter.set('in-progress')">In Progress</button>
          <button class="pill" [class.active]="statusFilter() === 'planned'" (click)="statusFilter.set('planned')">Planned</button>
        </div>
        <input type="search" placeholder="Filter milestones or steps…" aria-label="Filter roadmap" style="max-width:260px"
          [ngModel]="query()" (ngModelChange)="query.set($event)">
      </div>

      @for (group of filteredPhases(); track group.phase) {
        <section class="rm-phase">
          <div class="rm-phase-head">
            <h3>{{ group.phase }}</h3>
            <span class="tiny muted">{{ group.stepsDone }} / {{ group.stepsTotal }} steps ({{ group.pct }}%)</span>
          </div>

          <div class="rm-timeline">
            @for (m of group.items; track m.id) {
              <div class="card rm-card" [class]="'card rm-card st-' + m.status">
                <div class="row between" style="align-items:flex-start; gap:10px">
                  <div class="grow">
                    <div class="row" style="gap:8px; margin-bottom:4px">
                      <span class="st-pill" [class]="'st-pill ' + m.status">{{ statusLabel(m.status) }}</span>
                      @if (m.steps.length) {
                        <span class="tiny muted">{{ countDone(m) }}/{{ m.steps.length }} ticked</span>
                      }
                    </div>
                    <h4 style="margin:0 0 4px; font-size:16px">{{ m.title }}</h4>
                    @if (m.description) {
                      <p class="small muted" style="margin:0 0 10px">{{ m.description }}</p>
                    }
                  </div>
                  <div class="row" style="gap:4px">
                    <button class="btn small ghost" (click)="edit(m)">Edit</button>
                    <button class="btn small danger" (click)="remove(m)">×</button>
                  </div>
                </div>

                @if (m.steps.length) {
                  <ul class="rm-steps">
                    @for (step of m.steps; track $index; let si = $index) {
                      <li [class.checked]="step.done">
                        <label class="rm-step-lbl">
                          <input type="checkbox" [checked]="step.done" (change)="toggleStep(m, si)">
                          <span class="rm-step-txt">
                            {{ step.text }}
                            @if (step.note) { <span class="tiny muted"> — {{ step.note }}</span> }
                          </span>
                        </label>
                      </li>
                    }
                  </ul>
                }

                @if (m.doneWhen) {
                  <div class="rm-done-when">
                    <b>Done when:</b> {{ m.doneWhen }}
                  </div>
                }
              </div>
            }
          </div>
        </section>
      } @empty {
        <div class="card muted">No roadmap milestones yet. Click "+ Add milestone" to create your first phase.</div>
      }
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit milestone' : 'New milestone' }}</h2>
          <div class="grid two">
            <label class="field"><span class="lbl">Phase</span>
              <input type="text" [(ngModel)]="draft.phase" name="rmPhase" placeholder="e.g. Phase 3: Skill Sets & Balance" required></label>
            <label class="field"><span class="lbl">Status</span>
              <select [(ngModel)]="draft.status" name="rmStatus">
                <option value="planned">Planned</option>
                <option value="in-progress">In Progress</option>
                <option value="done">Done</option>
              </select></label>
          </div>
          <label class="field"><span class="lbl">Milestone title</span>
            <input type="text" [(ngModel)]="draft.title" name="rmTitle" required></label>
          <label class="field"><span class="lbl">Description</span>
            <textarea [(ngModel)]="draft.description" name="rmDesc" rows="2"></textarea></label>
          <label class="field"><span class="lbl">Done when (completion criterion)</span>
            <input type="text" [(ngModel)]="draft.doneWhen" name="rmDoneWhen"></label>
          <label class="field"><span class="lbl">Checklist steps (prefix with [x] for done, [ ] for open)</span>
            <textarea [(ngModel)]="draftStepsText" name="rmSteps" rows="7" placeholder="[x] Completed step&#10;[ ] Next step to build"></textarea></label>
          <div class="grid two">
            <label class="field"><span class="lbl">Phase order</span>
              <input type="number" [(ngModel)]="draft.phaseOrder" name="rmPhaseOrder" min="0" max="1000"></label>
            <label class="field"><span class="lbl">Sort order</span>
              <input type="number" [(ngModel)]="draft.sortOrder" name="rmSortOrder" min="0" max="10000"></label>
          </div>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn">{{ editing() ? 'Save milestone' : 'Add milestone' }}</button>
          </div>
        </form>
      </div>
    }
  `,
  styles: `
    .rm-wrap { display: flex; flex-direction: column; gap: 14px; }
    .rm-banner { background: linear-gradient(135deg, var(--panel) 0%, var(--accent-soft) 100%); }
    .rm-eyebrow { font-size: 11px; font-weight: 800; letter-spacing: .08em; color: var(--accent); }
    .rm-phase-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 8px; margin-top: 14px; }
    .rm-pchip { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 8px 10px; }
    .rm-pchip.done { border-color: var(--low); }
    .rm-pchip.done .bar > i { background: var(--low); }
    .pill { border: 1px solid var(--line); background: var(--panel); color: var(--muted); border-radius: 999px; padding: 5px 12px; font-size: 13px; font-weight: 600; cursor: pointer; }
    .pill.active { background: var(--accent); border-color: var(--accent); color: var(--accent-ink); }
    .rm-phase { display: flex; flex-direction: column; gap: 10px; }
    .rm-phase-head { display: flex; justify-content: space-between; align-items: baseline; padding-bottom: 4px; border-bottom: 2px solid var(--line); }
    .rm-phase-head h3 { margin: 0; font-size: 16px; }
    .rm-timeline { display: flex; flex-direction: column; gap: 10px; padding-left: 14px; border-left: 3px solid var(--line); }
    .rm-card { border-left: 4px solid var(--line); }
    .rm-card.st-done { border-left-color: var(--low); }
    .rm-card.st-in-progress { border-left-color: var(--accent); }
    .rm-card.st-planned { border-left-color: var(--med); }
    .st-pill { font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; }
    .st-pill.done { background: var(--low-soft); color: var(--low); }
    .st-pill.in-progress { background: var(--accent-soft); color: var(--accent); }
    .st-pill.planned { background: var(--med-soft); color: var(--med); }
    .rm-steps { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
    .rm-step-lbl { display: flex; align-items: flex-start; gap: 10px; cursor: pointer; font-size: 14px; line-height: 1.4; padding: 4px 6px; border-radius: 8px; }
    .rm-step-lbl:hover { background: var(--bg); }
    .rm-step-lbl input[type=checkbox] { margin-top: 2px; flex: 0 0 18px; width: 18px; height: 18px; }
    .rm-steps li.checked .rm-step-txt { text-decoration: line-through; color: var(--muted); }
    .rm-done-when { margin-top: 10px; padding: 8px 10px; border-radius: 8px; background: var(--bg); font-size: 12.5px; color: var(--muted); }
    .rm-done-when b { color: var(--text); }
  `
})
export class GameRoadmapTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly items = signal<RoadmapItem[]>([]);
  readonly statusFilter = signal('');
  readonly query = signal('');
  readonly dialogOpen = signal(false);
  readonly editing = signal<RoadmapItem | null>(null);
  readonly errors = signal<string[]>([]);
  draft: RoadmapItemInput = blankMilestone();
  draftStepsText = '';

  readonly totalSteps = computed(() => this.items().reduce((n, m) => n + m.steps.length, 0));
  readonly totalStepsDone = computed(() => this.items().reduce((n, m) => n + m.steps.filter(s => s.done).length, 0));
  readonly doneMilestones = computed(() => this.items().filter(m => m.status === 'done').length);
  readonly overallPct = computed(() => this.totalSteps() ? Math.round((this.totalStepsDone() / this.totalSteps()) * 100) : 0);

  readonly phases = computed<PhaseGroup[]>(() => this.groupByPhase(this.items()));

  readonly filteredPhases = computed<PhaseGroup[]>(() => {
    const st = this.statusFilter();
    const q = this.query().trim().toLowerCase();
    const list = this.items().filter(m => {
      if (st && m.status !== st) return false;
      if (!q) return true;
      return [m.phase, m.title, m.description, m.doneWhen, ...m.steps.map(s => s.text)].join(' ').toLowerCase().includes(q);
    });
    return this.groupByPhase(list);
  });

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      this.items.set(await this.store.roadmap(gid));
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  private groupByPhase(list: RoadmapItem[]): PhaseGroup[] {
    const map = new Map<string, PhaseGroup>();
    for (const m of list) {
      let g = map.get(m.phase);
      if (!g) {
        g = { phase: m.phase, phaseOrder: m.phaseOrder, items: [], stepsDone: 0, stepsTotal: 0, pct: 0 };
        map.set(m.phase, g);
      }
      g.items.push(m);
      g.stepsTotal += m.steps.length;
      g.stepsDone += m.steps.filter(s => s.done).length;
    }
    const out = Array.from(map.values()).sort((a, b) => a.phaseOrder - b.phaseOrder);
    for (const g of out) g.pct = g.stepsTotal ? Math.round((g.stepsDone / g.stepsTotal) * 100) : 0;
    return out;
  }

  countDone(m: RoadmapItem): number { return m.steps.filter(s => s.done).length; }
  statusLabel(st: string): string {
    return ({ done: 'Done', 'in-progress': 'In Progress', planned: 'Planned' } as Record<string, string>)[st] ?? st;
  }

  async toggleStep(m: RoadmapItem, idx: number): Promise<void> {
    const steps: RoadmapStep[] = m.steps.map((s, i) => i === idx ? { ...s, done: !s.done } : s);
    const doneCount = steps.filter(s => s.done).length;
    const status: RoadmapItem['status'] =
      steps.length > 0 && doneCount === steps.length ? 'done' :
      doneCount > 0 ? 'in-progress' : 'planned';
    const payload: RoadmapItemInput = {
      phase: m.phase, phaseOrder: m.phaseOrder, title: m.title, description: m.description,
      doneWhen: m.doneWhen, status, steps, sortOrder: m.sortOrder
    };
    try {
      const updated = await this.store.updateRoadmap(m.id, payload);
      this.items.update(arr => arr.map(x => x.id === updated.id ? updated : x));
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blankMilestone();
    this.draftStepsText = '';
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(m: RoadmapItem): void {
    this.editing.set(m);
    this.draft = {
      phase: m.phase, phaseOrder: m.phaseOrder, title: m.title, description: m.description,
      doneWhen: m.doneWhen, status: m.status, steps: m.steps, sortOrder: m.sortOrder
    };
    this.draftStepsText = m.steps.map(s => `${s.done ? '[x]' : '[ ]'} ${s.text}${s.note ? ' | ' + s.note : ''}`).join('\n');
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  close(): void {
    this.dialogOpen.set(false);
    this.editing.set(null);
    this.errors.set([]);
  }

  async save(): Promise<void> {
    const steps: RoadmapStep[] = this.draftStepsText.split('\n')
      .map(line => line.trim())
      .filter(Boolean)
      .map(line => {
        let done = false;
        let rest = line;
        if (/^\[x\]\s*/i.test(rest)) { done = true; rest = rest.replace(/^\[x\]\s*/i, ''); }
        else if (/^\[\s?\]\s*/.test(rest)) { rest = rest.replace(/^\[\s?\]\s*/, ''); }
        const [text, ...noteParts] = rest.split('|');
        return { text: text.trim(), done, note: noteParts.join('|').trim() };
      })
      .filter(s => s.text);
    const payload: RoadmapItemInput = { ...this.draft, steps };
    const current = this.editing();
    try {
      if (current) await this.store.updateRoadmap(current.id, payload);
      else await this.store.createRoadmap(this.gameId(), payload);
      this.ui.toast(current ? 'Milestone saved' : 'Milestone added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(m: RoadmapItem): void {
    this.ui.confirm('Delete "' + m.title + '"?', 'This removes the milestone from the roadmap.', 'Delete', async () => {
      try {
        await this.store.deleteRoadmap(m.id);
        this.ui.toast('Deleted "' + m.title + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

function blankMilestone(): RoadmapItemInput {
  return { phase: 'Phase 3: Skill Sets & Balance', phaseOrder: 3, title: '', description: '', doneWhen: '', status: 'planned', steps: [], sortOrder: 0 };
}
