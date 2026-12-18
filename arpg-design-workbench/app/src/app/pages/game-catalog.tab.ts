import { Component, computed, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { avgDamage, hostOf } from '../shared/helpers';

// Item catalog for this game: real items scraped from public sources (read-only). Data comes from item-catalog.js.
@Component({
  selector: 'app-game-catalog',
  imports: [FormsModule],
  template: `
    <div class="page-head">
      <h2 style="margin:0 0 4px">Item catalog</h2>
      @if (data(); as d) { <p class="small muted" style="margin:0">Source: {{ d.source }}. {{ d.note }}</p> }
    </div>

    @if (data(); as d) {
      <div class="card">
        <div class="grid two">
          <label class="field" style="margin:0"><span class="lbl">Type</span>
            <select [ngModel]="kind()" (ngModelChange)="pickKind($event)" name="kind">
              <option value="">All types ({{ kinds().length }})</option>
              @for (k of kinds(); track k) { <option [value]="k">{{ k }}</option> }
            </select></label>
          <label class="field" style="margin:0"><span class="lbl">Category</span>
            <select [ngModel]="cat()" (ngModelChange)="pick(cat, $event)" name="cat">
              <option value="">All categories ({{ cats().length }})</option>
              @for (c of cats(); track c) { <option [value]="c">{{ c }}</option> }
            </select></label>
        </div>
        <div class="grid two" style="margin-top:6px">
          <label class="field" style="margin:0"><span class="lbl">Search</span>
            <input type="search" [ngModel]="q()" (ngModelChange)="pick(q, $event)" name="q" placeholder="Name, stats…"></label>
          <label class="field" style="margin:0"><span class="lbl">Sort</span>
            <select [ngModel]="sort()" (ngModelChange)="pick(sort, $event)" name="sort">
              <option value="lvl">Level requirement</option>
              <option value="dmg">Average damage</option>
              <option value="name">Name</option>
            </select></label>
        </div>
        <p class="tiny muted" style="margin:10px 0 0">{{ rows().length }} of {{ d.items.length }} items</p>
      </div>

      <div class="card" style="margin-top:12px;padding:0 14px">
        <div class="table-wrap">
          <table class="data stack" id="catalogTable">
            <thead><tr><th>Item</th><th>Type</th><th>Base</th><th>Category</th><th>Tier</th><th>Damage</th><th>Defense</th><th>Speed</th><th>Requirements</th><th>Other</th><th>Source</th></tr></thead>
            <tbody>
              @for (it of visible(); track $index) {
                <tr>
                  <td data-label="Item"><b>{{ it.n }}</b></td>
                  <td data-label="Type" class="small">{{ it.k || 'Base' }}</td>
                  <td data-label="Base" class="small">{{ it.b || '' }}</td>
                  <td data-label="Category" class="small">{{ it.c }}</td>
                  <td data-label="Tier" class="small">{{ it.t || '' }}</td>
                  <td data-label="Damage" class="small">{{ it.dmg || '' }}</td>
                  <td data-label="Defense" class="small">{{ it.def || '' }}</td>
                  <td data-label="Speed" class="small">{{ it.spd || '' }}</td>
                  <td data-label="Requirements" class="small">{{ it.req || '' }}</td>
                  <td data-label="Other" class="small">{{ it.o || '' }}</td>
                  <td data-label="Source" class="small">@if (it.src) { <a [href]="it.src" target="_blank" rel="noopener noreferrer">{{ host(it.src) }}</a> }</td>
                </tr>
              } @empty {
                <tr><td colspan="11" class="muted">No items match these filters.</td></tr>
              }
            </tbody>
          </table>
        </div>
        @if (rows().length > shown()) {
          <div style="padding:10px 0"><button class="btn ghost block" (click)="shown.set(shown() + 150)">Show more ({{ rows().length - shown() }} left)</button></div>
        }
      </div>
    } @else {
      <div class="card"><p class="muted">No item catalog for this game yet.</p></div>
    }
  `
})
export class GameCatalogTab {
  readonly id = input<string>('');

  private readonly catalog: Record<string, any> = (globalThis as any).ARPGWB_CATALOG || {};
  readonly data = computed(() => {
    const d = this.catalog[this.id()];
    return d && Array.isArray(d.items) ? d : null;
  });
  readonly kind = signal('');
  readonly cat = signal('');
  readonly q = signal('');
  readonly sort = signal('lvl');
  readonly shown = signal(150);
  readonly host = hostOf;

  readonly kinds = computed(() => {
    const d = this.data();
    if (!d) return [];
    return [...new Set<string>(d.items.map((it: any) => it.k || 'Base'))];
  });
  readonly cats = computed(() => {
    const d = this.data();
    if (!d) return [];
    const k = this.kind();
    const list = d.items.filter((it: any) => !k || (it.k || 'Base') === k).map((it: any) => it.c as string);
    return [...new Set<string>(list)].sort();
  });
  readonly rows = computed(() => {
    const d = this.data();
    if (!d) return [];
    const k = this.kind(), c = this.cat(), q = this.q().trim().toLowerCase(), sort = this.sort();
    const filtered = d.items.filter((it: any) => {
      if (k && (it.k || 'Base') !== k) return false;
      if (c && it.c !== c) return false;
      return !q || [it.n, it.b, it.c, it.t, it.dmg, it.def, it.o].join(' ').toLowerCase().includes(q);
    });
    return filtered.sort((a: any, b: any) => {
      if (sort === 'name') return a.n.localeCompare(b.n);
      if (sort === 'dmg') return avgDamage(b.dmg) - avgDamage(a.dmg) || a.n.localeCompare(b.n);
      return (a.lvl || 0) - (b.lvl || 0) || a.c.localeCompare(b.c) || a.n.localeCompare(b.n);
    });
  });
  readonly visible = computed(() => this.rows().slice(0, this.shown()));

  pickKind(v: string): void {
    this.kind.set(v);
    this.cat.set('');
    this.shown.set(150);
  }

  pick<T>(sig: { set: (v: T) => void }, v: T): void {
    sig.set(v);
    this.shown.set(150);
  }
}
