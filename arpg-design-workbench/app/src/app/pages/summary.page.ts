import { Component, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { WorkbenchStore } from '../services/workbench.store';
import { MatchCard } from '../shared/match-card';
import { IssueCard } from '../shared/issue-card';

// Summary: how close my configuration is to each reference, the top risks, and a comparison table.
@Component({
  selector: 'app-summary',
  imports: [RouterLink, MatchCard, IssueCard],
  template: `
    <div class="page-head">
      <h1>Summary</h1>
      <p class="muted small" style="margin:0">Sliders are on the My Game page. Everything here updates as you change them.</p>
    </div>

    <div class="row" style="margin-bottom:12px">
      <span class="chip">Closest: <b id="ro-closest">{{ closest() }}</b></span>
      <span class="chip">Match: <b id="ro-score">{{ closestScore() }}</b></span>
      <span class="chip">Platform: <b>{{ store.myGame().config.platform }}</b></span>
    </div>

    <div class="grid two">
      <section class="card">
        <h2>Top 2 matches</h2>
        @for (m of top2(); track m.refId; let i = $index) {
          <app-match-card [match]="m" [rank]="i + 1" style="display:block;margin-bottom:10px" />
        } @empty {
          <p class="muted">No reference has scores yet. <a routerLink="/games">Open Games</a> to add them.</p>
        }
      </section>

      <section class="card">
        <h2>Top 2 design risks</h2>
        @for (r of store.derived().risks; track r.id) {
          <app-issue-card [issue]="r" style="display:block;margin-bottom:10px" />
        } @empty {
          <p class="muted">No conflicts fired and no recommendations apply.</p>
        }
        <p class="tiny muted">Conflicts (red) are rule-based. Recommendations (purple) are general guidance.</p>
      </section>
    </div>

    <section class="card" style="margin-top:12px">
      <div class="row between">
        <h2 style="margin:0">Comparison</h2>
        <span class="tiny muted">{{ selectionLabel() }}</span>
      </div>
      <details class="fold" style="margin:8px 0">
        <summary>Choose games for the table</summary>
        <div class="grid two" style="margin-top:6px">
          @for (g of store.references(); track g.id) {
            <label class="row" style="min-height:40px">
              <input type="checkbox" [checked]="isSelected(g.id)" (change)="toggle(g.id, $any($event.target).checked)">
              <span>{{ g.name }}</span>
            </label>
          }
        </div>
        <button class="btn ghost small" style="margin-top:6px" (click)="store.clearSelectedRefs()">Back to auto (top 2)</button>
      </details>

      <div class="table-wrap">
        <table class="data" id="compareTable">
          <thead>
            <tr>
              <th>Dimension</th>
              <th class="num">My game</th>
              @for (g of compared(); track g.id) {
                <th class="num">{{ g.name }}<br><span class="tiny">{{ matchText(g.id) }}</span></th>
              }
            </tr>
          </thead>
          <tbody>
            @for (dim of dims; track dim.key) {
              <tr>
                <td>{{ dim.label }}</td>
                <td class="num">{{ store.derived().profile[dim.key] }}</td>
                @for (g of compared(); track g.id) {
                  <td class="num">{{ g.dimensions[dim.key].score ?? '–' }}</td>
                }
              </tr>
            }
            <tr>
              <td>Platform</td>
              <td class="num">{{ store.myGame().config.platform }}</td>
              @for (g of compared(); track g.id) { <td class="num">{{ g.platforms.join(', ') || '–' }}</td> }
            </tr>
            <tr>
              <td>Status</td>
              <td class="num"></td>
              @for (g of compared(); track g.id) { <td class="num"><span class="badge">{{ g.status }}</span></td> }
            </tr>
          </tbody>
        </table>
      </div>
      @if (!compared().length) { <p class="muted small">No games selected.</p> }
      <p class="tiny muted" style="margin-top:8px">My game values come from the sliders (formulas on the Rules page). "Real data" entries were researched from public sources.</p>
    </section>
  `
})
export class SummaryPage {
  readonly store = inject(WorkbenchStore);
  readonly dims: any[] = this.store.dimensions;

  readonly top2 = computed(() => this.store.derived().ranking.filter((m: any) => m.score !== null).slice(0, 2));
  readonly closest = computed(() => {
    const top = this.store.derived().ranking[0];
    return top && top.score !== null ? top.name : 'none scored';
  });
  readonly closestScore = computed(() => {
    const top = this.store.derived().ranking[0];
    return top && top.score !== null ? top.score + '%' : 'n/a';
  });
  readonly compared = computed(() => {
    const d = this.store.derived();
    const order = d.ranking.map((m: any) => m.refId);
    return this.store.references()
      .filter(r => d.selected.indexOf(r.id) >= 0)
      .sort((a, b) => order.indexOf(a.id) - order.indexOf(b.id));
  });
  readonly selectionLabel = computed(() => (this.store.state().selectedRefs.length ? 'custom selection' : 'auto: top 2'));

  isSelected(id: string): boolean {
    return this.store.derived().selected.indexOf(id) >= 0;
  }

  toggle(id: string, on: boolean): void {
    this.store.toggleSelectedRef(id, on);
  }

  matchText(id: string): string {
    const m = this.store.derived().ranking.find((x: any) => x.refId === id);
    return m && m.score !== null ? m.score + '% match' : 'no score';
  }
}
