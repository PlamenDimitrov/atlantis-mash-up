import { Component, input } from '@angular/core';

// A conflict (rule fired) or a recommendation, with its suggested solutions.
@Component({
  selector: 'app-issue-card',
  template: `
    <div class="card inner" [class.conflict]="issue().kind === 'conflict'" [class.rec]="issue().kind !== 'conflict'">
      <div class="row">
        @if (issue().kind === 'conflict') {
          <span class="tag conf">Conflict</span><span [class]="'sev ' + issue().severity">{{ issue().severity }}</span>
        } @else {
          <span class="tag rec">Recommendation</span>
        }
        <b>{{ issue().title }}</b>
      </div>
      <div class="tiny muted" style="margin-top:4px">Rule {{ issue().id }} · inputs: {{ issue().inputs.join(', ') }}</div>
      <p style="margin:8px 0">{{ issue().explanation }}</p>
      <div class="small"><b>Suggested solutions</b></div>
      <ul class="small" style="margin:4px 0 0 18px;padding:0">
        @for (s of issue().solutions; track $index) { <li>{{ s }}</li> }
      </ul>
    </div>
  `
})
export class IssueCard {
  readonly issue = input.required<any>();
}
