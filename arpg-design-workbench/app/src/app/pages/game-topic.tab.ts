import { Component, computed, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Fact, Flag, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';
import { hostOf, isHttpUrl } from '../shared/helpers';

// Heroes, Item Facts, Upgrade System and Potions share this tab. The topic comes from the route data.
@Component({
  selector: 'app-game-topic',
  imports: [FormsModule],
  template: `
    @if (game(); as g) {
      <div class="page-head">
        <h2 style="margin:0 0 4px">{{ info()?.label }}</h2>
        <p class="small muted" style="margin:0">{{ info()?.hint }}</p>
      </div>

      <div class="card">
        <div class="row between">
          <b>{{ facts().length }} sourced {{ facts().length === 1 ? 'fact' : 'facts' }}</b>
          <span class="tiny muted">"verified" = a public source supports it · "subjective" = my reading</span>
        </div>

        @if (facts().length) {
          <div class="table-wrap" style="margin-top:8px">
            <table class="data stack">
              <thead><tr><th>Fact</th><th>Details</th><th>Flag</th><th>Source</th><th></th></tr></thead>
              <tbody>
                @for (f of facts(); track f.id) {
                  <tr [attr.data-fact]="f.id">
                    <td data-label="Fact"><b>{{ f.title }}</b></td>
                    <td data-label="Details" class="small">{{ f.note }}</td>
                    <td data-label="Flag"><span class="badge" [class]="f.flag === 'verified' ? 'badge res' : 'badge nr'">{{ f.flag }}</span></td>
                    <td data-label="Source" class="small">
                      @if (f.sourceUrl) { <a [href]="f.sourceUrl" target="_blank" rel="noopener noreferrer">{{ host(f.sourceUrl) }}</a> }
                      @else { <span class="muted">none</span> }
                    </td>
                    <td class="actions-cell"><button class="btn small danger" (click)="remove(f)">Delete</button></td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
        } @else {
          <p class="muted small" style="margin-top:8px">No sourced facts for this game yet.</p>
        }
      </div>

      <details class="card fold" style="margin-top:12px" [open]="formOpen()" (toggle)="formOpen.set($any($event.target).open)">
        <summary>Add a sourced fact</summary>
        <div class="grid two" style="margin-top:8px">
          <label class="field" style="margin:0"><span class="lbl">Title</span>
            <input type="text" [(ngModel)]="draft.title" name="factTitle" placeholder="Fact title"></label>
          <label class="field" style="margin:0"><span class="lbl">Source URL</span>
            <input type="url" [(ngModel)]="draft.sourceUrl" name="factUrl" placeholder="https://…"></label>
        </div>
        <label class="field"><span class="lbl">Flag</span>
          <select [(ngModel)]="draft.flag" name="factFlag">
            @for (fl of flags; track fl) { <option [value]="fl">{{ fl }}</option> }
          </select></label>
        <label class="field"><span class="lbl">What the source says</span>
          <textarea [(ngModel)]="draft.note" name="factNote"></textarea></label>
        @if (errors().length) {
          <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
        }
        <div class="actions"><button class="btn" (click)="add()">Add fact</button></div>
      </details>
    } @else {
      <div class="msg err">No game with id "{{ id() }}".</div>
    }
  `
})
export class GameTopicTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly topic = input<string>('heroes');

  readonly flags = this.store.flags;
  readonly formOpen = signal(false);
  readonly errors = signal<string[]>([]);
  readonly hostFn = hostOf;
  draft: { title: string; note: string; sourceUrl: string; flag: Flag } = { title: '', note: '', sourceUrl: '', flag: 'verified' };

  readonly game = computed(() => this.store.references().find(r => r.id === this.id()));
  readonly info = computed(() => this.store.topics.find((t: any) => t.key === this.topic()));
  readonly facts = computed<Fact[]>(() => this.game()?.topics?.[this.topic()] ?? []);

  host(url: string): string { return this.hostFn(url); }

  add(): void {
    const errs: string[] = [];
    const g = this.game();
    if (!this.draft.title.trim()) errs.push('Enter a title.');
    if (!isHttpUrl(this.draft.sourceUrl.trim())) errs.push('Source must start with http:// or https://');
    if (!this.draft.sourceUrl.trim() && this.draft.flag === 'verified') errs.push('A verified fact needs a source URL; add one or mark it subjective.');
    this.errors.set(errs);
    if (errs.length || !g) return;
    this.store.addFact(g.id, this.topic(), {
      title: this.draft.title.trim(), note: this.draft.note, sourceUrl: this.draft.sourceUrl.trim(), flag: this.draft.flag
    });
    this.draft = { title: '', note: '', sourceUrl: '', flag: 'verified' };
    this.ui.toast('Fact added');
  }

  remove(f: Fact): void {
    const g = this.game();
    if (!g) return;
    this.ui.confirm('Delete "' + f.title + '"?', 'This removes the fact from ' + g.name + '.', 'Delete', () => {
      this.store.deleteFact(g.id, this.topic(), f.id);
      this.ui.toast('Fact deleted');
    });
  }
}
