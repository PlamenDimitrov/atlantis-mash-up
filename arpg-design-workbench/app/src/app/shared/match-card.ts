import { Component, input } from '@angular/core';

// One reference's match: score bar plus each dimension's explanation.
@Component({
  selector: 'app-match-card',
  template: `
    <div class="card inner">
      <div class="row between">
        <b>#{{ rank() }} {{ match().name }}</b>
        <span class="match">{{ match().score }}%</span>
      </div>
      <div class="bar" style="margin:8px 0"><i [style.width.%]="match().score"></i></div>
      <div class="tiny muted">Coverage {{ match().coverage }} dimensions · status {{ match().status }}</div>
      <ul class="small" style="margin:8px 0 0 18px;padding:0">
        @for (p of match().parts; track p.key) {
          <li><b>{{ p.label }}:</b> {{ p.explanation }}</li>
        }
      </ul>
    </div>
  `
})
export class MatchCard {
  readonly match = input.required<any>();
  readonly rank = input(1);
}
