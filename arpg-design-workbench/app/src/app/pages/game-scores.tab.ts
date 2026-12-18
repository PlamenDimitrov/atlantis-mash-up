import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Dimension, Flag, Game, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';
import { isHttpUrl } from '../shared/helpers';

import Core from '../core/workbench-core';
const Model: any = (Core as any).Model;

interface DimDraft { score: number | null; flag: Flag; sourceUrl: string; note: string; }

// Scores: the 0-100 placement of this game on each comparison dimension, with the note and source for it.
@Component({
  selector: 'app-game-scores',
  imports: [FormsModule],
  template: `
    @if (game(); as g) {
      <div class="page-head">
        <h2 style="margin:0 0 4px">Scores</h2>
        <p class="small muted" style="margin:0">0–100 on each dimension, using the same scale as My Game. Empty = not scored yet, so the game is skipped in that dimension.</p>
      </div>

      @for (dim of dims; track dim.key) {
        <div class="card" style="margin-bottom:12px" [attr.data-dim]="dim.key">
          <div class="row between">
            <b>{{ dim.label }}</b>
            <span class="tiny muted">0 = {{ dim.low }} · 100 = {{ dim.high }}</span>
          </div>
          <div class="grid two" style="margin-top:8px">
            <label class="field" style="margin:0"><span class="lbl">Score (0–100)</span>
              <input type="number" min="0" max="100" step="1" placeholder="empty" [(ngModel)]="draft[dim.key].score" [name]="dim.key + 'Score'"></label>
            <label class="field" style="margin:0"><span class="lbl">Flag</span>
              <select [(ngModel)]="draft[dim.key].flag" [name]="dim.key + 'Flag'">
                @for (fl of flags; track fl) { <option [value]="fl">{{ fl }}</option> }
              </select></label>
          </div>
          <label class="field"><span class="lbl">Source URL</span>
            <input type="url" placeholder="https://… (optional)" [(ngModel)]="draft[dim.key].sourceUrl" [name]="dim.key + 'Src'"></label>
          <label class="field" style="margin-bottom:0"><span class="lbl">Note</span>
            <textarea [(ngModel)]="draft[dim.key].note" [name]="dim.key + 'Note'" placeholder="What the source supports and how the score was placed"></textarea></label>
        </div>
      }

      @if (errors().length) {
        <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
      }
      <div class="row" style="justify-content:flex-end">
        <button class="btn ghost" (click)="reset(g)">Discard changes</button>
        <button class="btn" id="saveScores" (click)="save(g)">Save scores</button>
      </div>
    } @else {
      <div class="msg err">No game with id "{{ id() }}".</div>
    }
  `
})
export class GameScoresTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly dims: any[] = Model.DIMENSIONS;
  readonly flags = this.store.flags;
  readonly errors = signal<string[]>([]);
  draft: Record<string, DimDraft> = {};

  readonly game = computed(() => this.store.references().find(r => r.id === this.id()));

  constructor() {
    // A different game was opened (switcher or route): reload the draft from that game.
    effect(() => {
      const g = this.game();
      if (g) untracked(() => this.reset(g, false));
    });
  }

  reset(g: Game, notify = true): void {
    const d: Record<string, DimDraft> = {};
    this.dims.forEach((dim: any) => {
      const v: Dimension = g.dimensions[dim.key] || { note: '', score: null, sourceUrl: '', flag: 'subjective' };
      d[dim.key] = { score: v.score, flag: v.flag, sourceUrl: v.sourceUrl, note: v.note };
    });
    this.draft = d;
    this.errors.set([]);
    if (notify) this.ui.toast('Changes discarded');
  }

  save(g: Game): void {
    const errs: string[] = [];
    const dimensions: Record<string, Dimension> = {};
    this.dims.forEach((dim: any) => {
      const v = this.draft[dim.key];
      const score = v.score === null || (v.score as any) === '' ? null : Number(v.score);
      if (!Model.isScore(score)) errs.push(dim.label + ': score must be empty or 0–100.');
      if (!isHttpUrl(v.sourceUrl.trim())) errs.push(dim.label + ': source must start with http:// or https://');
      dimensions[dim.key] = { note: v.note, score, sourceUrl: v.sourceUrl.trim(), flag: v.flag };
    });
    this.errors.set(errs);
    if (errs.length) return;
    this.store.saveGame(g.id, { dimensions: { ...g.dimensions, ...dimensions } });
    this.ui.toast('Scores saved');
  }
}
