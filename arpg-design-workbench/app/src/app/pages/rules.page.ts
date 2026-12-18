import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { WorkbenchStore } from '../services/workbench.store';
import { IssueCard } from '../shared/issue-card';
import Core from '../core/workbench-core';

const C: any = Core;

// Rules: the scoring formulas and weights, the ranking, and the conflict and recommendation rules.
@Component({
  selector: 'app-rules',
  imports: [FormsModule, IssueCard],
  template: `
    <div class="page-head"><h1>Rules</h1><p class="muted small" style="margin:0">How scores are made, and which design conflicts apply.</p></div>

    <section class="card">
      <h2>How scoring works</h2>
      <p class="tiny" style="font-family:ui-monospace,Consolas,monospace">{{ similarityFormula }}</p>
      <p class="tiny" style="font-family:ui-monospace,Consolas,monospace">{{ platformFormula }}</p>
      <p class="tiny muted">References with no dimension scores get no match score and are listed last. Scores are rounded to one decimal.</p>
      <div class="table-wrap">
        <table class="data stack">
          <thead><tr><th>Dimension</th><th>0 means</th><th>100 means</th><th>My value formula</th><th class="num">My value</th></tr></thead>
          <tbody>
            @for (dim of store.dimensions; track dim.key) {
              <tr>
                <td data-label="Dimension"><b>{{ dim.label }}</b></td>
                <td data-label="0 means" class="small">{{ dim.low }}</td>
                <td data-label="100 means" class="small">{{ dim.high }}</td>
                <td data-label="Formula" class="small" style="font-family:ui-monospace,Consolas,monospace">{{ dim.mine }}</td>
                <td data-label="My value" class="num">{{ store.derived().profile[dim.key] }}</td>
              </tr>
            }
          </tbody>
        </table>
      </div>
    </section>

    <section class="card" style="margin-top:12px">
      <div class="row between"><h2 style="margin:0">Weights</h2>
        <button class="btn small ghost" (click)="store.resetWeights()">Restore defaults</button></div>
      <p class="hint" style="margin:6px 0 4px">Range 0 to 3. Monetization counts most (1.5). Community Lessons and Platform Fit count half. 0 removes a dimension.</p>
      <div class="grid two">
        @for (k of store.weightKeys; track k) {
          <label class="field" style="margin:0">
            <span class="lbl">{{ labelOf(k) }} <output>{{ store.state().weights[k] }}</output></span>
            <input type="range" min="0" max="3" step="0.1" [value]="store.state().weights[k]" [attr.aria-label]="labelOf(k)"
              (input)="store.setWeight(k, +$any($event.target).value)">
          </label>
        }
      </div>
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Ranking</h2>
      <div class="table-wrap">
        <table class="data" id="rankTable">
          <thead><tr><th>#</th><th>Game</th><th class="num">Match</th><th style="width:30%">Bar</th><th class="num">Coverage</th></tr></thead>
          <tbody>
            @for (m of store.derived().ranking; track m.refId; let i = $index) {
              <tr [attr.data-rank-id]="m.refId">
                <td>{{ i + 1 }}</td>
                <td>{{ m.name }}</td>
                <td class="num match">{{ m.score === null ? '–' : m.score + '%' }}</td>
                <td><div class="bar"><i [style.width.%]="m.score || 0"></i></div></td>
                <td class="num">{{ m.coverage }}</td>
              </tr>
            } @empty { <tr><td colspan="5" class="muted">No games yet.</td></tr> }
          </tbody>
        </table>
      </div>
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Conflicts (rule fired): {{ store.derived().conflicts.length }}</h2>
      @for (c of store.derived().conflicts; track c.id) { <app-issue-card [issue]="c" style="display:block;margin-bottom:10px" /> }
      @empty { <p class="muted">No conflict rule fired for the current configuration.</p> }
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Recommendations (guidance, not conflicts): {{ store.derived().recs.length }}</h2>
      @for (r of store.derived().recs; track r.id) { <app-issue-card [issue]="r" style="display:block;margin-bottom:10px" /> }
      @empty { <p class="muted">None apply right now.</p> }
    </section>

    <section class="card" style="margin-top:12px">
      <h2>All conflict rules</h2>
      <div class="table-wrap">
        <table class="data stack">
          <thead><tr><th>Id</th><th>Inputs</th><th>Condition</th><th>Severity</th><th>State</th></tr></thead>
          <tbody>
            @for (r of rules; track r.id) {
              <tr [attr.data-rule]="r.id">
                <td data-label="Id" class="small">{{ r.id }}</td>
                <td data-label="Inputs" class="small">{{ r.inputs.join(', ') }}</td>
                <td data-label="Condition" class="small">{{ r.conditionText }}</td>
                <td data-label="Severity"><span class="sev" [class]="'sev ' + r.severity">{{ r.severity }}</span></td>
                <td data-label="State">{{ firedIds().indexOf(r.id) >= 0 ? 'FIRED' : 'clear' }}</td>
              </tr>
            }
          </tbody>
        </table>
      </div>
    </section>
  `
})
export class RulesPage {
  readonly store = inject(WorkbenchStore);
  readonly rules: any[] = C.Conflicts.RULES;
  readonly similarityFormula: string = C.Scoring.SIMILARITY_FORMULA;
  readonly platformFormula: string = C.Scoring.PLATFORM_FORMULA;

  firedIds(): string[] {
    return this.store.derived().conflicts.map((c: any) => c.id);
  }

  labelOf(k: string): string {
    if (k === 'platform') return 'Platform Fit';
    const d = this.store.dimensions.find((x: any) => x.key === k);
    return d ? d.label : k;
  }
}
