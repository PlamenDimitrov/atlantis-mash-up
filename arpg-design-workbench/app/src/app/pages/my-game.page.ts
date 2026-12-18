import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Config, Item, Note, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';
import { fmtDate } from '../shared/helpers';

type NoteKey = 'plans' | 'strategies' | 'notes';

// My Game: name, pitch, the design sliders, my items and gear, and my plans, strategies and notes.
@Component({
  selector: 'app-my-game',
  imports: [FormsModule],
  template: `
    <div class="page-head"><h1>My Game</h1></div>

    <section class="card">
      <h2>Basics</h2>
      <label class="field"><span class="lbl">Name</span>
        <input type="text" [value]="store.myGame().name" (change)="store.patchMyGame({ name: $any($event.target).value })"></label>
      <label class="field"><span class="lbl">Pitch</span>
        <textarea [value]="store.myGame().pitch || ''" (change)="store.patchMyGame({ pitch: $any($event.target).value })" placeholder="One-paragraph pitch"></textarea></label>
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Design sliders</h2>
      <label class="field"><span class="lbl">Target platform</span>
        <select [value]="cfg().platform" (change)="store.setConfig('platform', $any($event.target).value)">
          @for (p of store.platforms; track p) { <option [value]="p" [selected]="p === cfg().platform">{{ p }}</option> }
        </select></label>
      @for (s of sliders; track s.key) {
        <label class="field">
          <span class="lbl">{{ s.label }} <output>{{ cfg()[s.key] }}</output></span>
          <input type="range" min="0" max="100" step="1" [value]="cfg()[s.key]" [attr.aria-label]="s.label"
            (input)="store.setConfig(s.key, +$any($event.target).value)">
          <div class="ends"><span>{{ s.low }}</span><span>{{ s.high }}</span></div>
        </label>
      }
      <p class="hint">Endgame Content Depth feeds the "fast progression with limited endgame" rule. Values save automatically.</p>
    </section>

    <section class="card" style="margin-top:12px">
      <div class="row between"><h2 style="margin:0">Items and gear</h2></div>
      <div class="grid two" style="margin-top:10px">
        <label class="field" style="margin:0"><span class="lbl">Name</span>
          <input type="text" [(ngModel)]="itemDraft.name" name="itemName" placeholder="Item name"></label>
        <label class="field" style="margin:0"><span class="lbl">Type</span>
          <select [(ngModel)]="itemDraft.type" name="itemType">
            @for (t of store.itemTypes; track t) { <option [value]="t">{{ t }}</option> }
          </select></label>
      </div>
      <label class="field"><span class="lbl">Notes</span>
        <textarea [(ngModel)]="itemDraft.notes" name="itemNotes" placeholder="Stats, source, sink, rarity…"></textarea></label>
      @if (itemError()) { <div class="msg err">{{ itemError() }}</div> }
      <div class="row" style="margin-bottom:10px">
        <button class="btn" (click)="saveItem()">{{ editingItem() ? 'Save item' : 'Add item' }}</button>
        @if (editingItem()) { <button class="btn ghost" (click)="resetItem()">Cancel</button> }
      </div>

      @if (store.myGame().items.length) {
        <div class="table-wrap">
          <table class="data stack">
            <thead><tr><th>Name</th><th>Type</th><th>Notes</th><th></th></tr></thead>
            <tbody>
              @for (it of store.myGame().items; track it.id) {
                <tr>
                  <td data-label="Name"><b>{{ it.name }}</b></td>
                  <td data-label="Type">{{ it.type }}</td>
                  <td data-label="Notes" class="small">{{ it.notes }}</td>
                  <td class="actions-cell">
                    <div class="row" style="justify-content:flex-end">
                      <button class="btn small ghost" (click)="editItem(it)">Edit</button>
                      <button class="btn small danger" (click)="removeItem(it)">Delete</button>
                    </div>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      } @else { <p class="muted small">No items yet.</p> }
    </section>

    <div class="grid" style="margin-top:12px">
      @for (sec of sections; track sec.key) {
        <section class="card">
          <h2>{{ sec.label }}</h2>
          <input type="text" [(ngModel)]="noteDraft[sec.key].title" [name]="sec.key + 'Title'" placeholder="Title">
          <textarea style="margin-top:6px" [(ngModel)]="noteDraft[sec.key].body" [name]="sec.key + 'Body'" placeholder="Details"></textarea>
          <div style="margin:8px 0"><button class="btn small" (click)="addNote(sec.key)">Add</button></div>
          @for (n of store.myGame()[sec.key]; track n.id) {
            <div class="card inner" style="margin-top:8px">
              <div class="row between">
                <b>{{ n.title }}</b>
                <span class="tiny muted">{{ fmt(n.updated) }}</span>
              </div>
              <textarea class="small" style="margin-top:6px" [value]="n.body"
                (change)="store.updateNote(sec.key, n.id, { body: $any($event.target).value })"></textarea>
              <div style="text-align:right;margin-top:6px"><button class="btn small danger" (click)="removeNote(sec.key, n)">Delete</button></div>
            </div>
          } @empty { <p class="muted tiny" style="margin-top:8px">Nothing yet.</p> }
        </section>
      }
    </div>
  `
})
export class MyGamePage {
  readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);
  readonly fmt = fmtDate;
  readonly cfg = () => this.store.myGame().config;
  readonly sliders = this.store.sliders as { key: keyof Config; label: string; low: string; high: string }[];

  readonly sections: { key: NoteKey; label: string }[] = [
    { key: 'plans', label: 'Plans' },
    { key: 'strategies', label: 'Strategies' },
    { key: 'notes', label: 'Other design notes' }
  ];
  readonly editingItem = signal<string | null>(null);
  readonly itemError = signal('');
  itemDraft: { name: string; type: string; notes: string } = { name: '', type: 'Weapon', notes: '' };
  noteDraft: Record<NoteKey, { title: string; body: string }> = {
    plans: { title: '', body: '' }, strategies: { title: '', body: '' }, notes: { title: '', body: '' }
  };

  saveItem(): void {
    if (!this.itemDraft.name.trim()) { this.itemError.set('Enter an item name.'); return; }
    const item: Item = {
      id: this.editingItem() || '', name: this.itemDraft.name.trim(), type: this.itemDraft.type, notes: this.itemDraft.notes
    };
    this.store.saveItem(item);
    this.ui.toast(this.editingItem() ? 'Item saved' : 'Item added');
    this.resetItem();
  }

  editItem(it: Item): void {
    this.editingItem.set(it.id);
    this.itemDraft = { name: it.name, type: it.type, notes: it.notes };
    this.itemError.set('');
  }

  resetItem(): void {
    this.editingItem.set(null);
    this.itemDraft = { name: '', type: 'Weapon', notes: '' };
    this.itemError.set('');
  }

  removeItem(it: Item): void {
    this.ui.confirm('Delete "' + it.name + '"?', 'This removes the item from My Game.', 'Delete', () => {
      this.store.deleteItem(it.id);
      if (this.editingItem() === it.id) this.resetItem();
    });
  }

  addNote(key: NoteKey): void {
    const d = this.noteDraft[key];
    if (!d.title.trim() && !d.body.trim()) return;
    this.store.addNote(key, d.title, d.body);
    this.noteDraft[key] = { title: '', body: '' };
  }

  removeNote(key: NoteKey, n: Note): void {
    this.ui.confirm('Delete "' + n.title + '"?', 'This note will be removed.', 'Delete', () => this.store.deleteNote(key, n.id));
  }
}
