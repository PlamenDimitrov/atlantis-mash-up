import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { TypeEntry, WorkbenchStore } from '../services/workbench.store';

@Component({
  selector: 'app-game-research',
  imports: [FormsModule],
  template: `
    <h2>{{ title }}</h2>
    @if (table) {
      <table class="card" style="width:100%">
        <thead><tr><th>Name</th><th>Description</th>@if (quest) { <th>Fact</th> }<th></th></tr></thead>
        <tbody>
          @for (row of rows(); track row.id) {
            <tr><td>{{row.name}}</td><td>{{decode(row.description).description}}</td>
              @if (quest) { <td>{{decode(row.description).fact}}</td> }
              <td><button class="btn small" (click)="edit(row)">Edit</button>
                <button class="btn small danger" (click)="remove(row)">Delete</button></td></tr>
          }
        </tbody>
      </table>
      <div class="card form">
        <label class="field"><span class="lbl">Name</span><input [(ngModel)]="name"></label>
        <label class="field"><span class="lbl">Description</span><textarea [(ngModel)]="description"></textarea></label>
        @if (quest) { <label class="field"><span class="lbl">Fact</span><input [(ngModel)]="fact"></label> }
        <div class="row"><button class="btn" (click)="saveRow()">{{editing ? 'Save' : 'Add'}}</button>
          @if (editing) { <button class="btn ghost" (click)="clear()">Cancel</button> }</div>
      </div>
    }
    @if (!quest) {
      <div class="card form">
        <label class="field"><span class="lbl">{{table ? 'How pots work' : title}}</span>
          <textarea rows="12" [(ngModel)]="notes"></textarea></label>
        <button class="btn" (click)="saveNotes()">Save</button>
      </div>
    }
    @if (hasAiProposal) {
      <div class="card form" style="margin-top:12px; border-left:4px solid var(--rec)">
        <div class="row between" style="margin-bottom:6px">
          <span class="tag rec">AI PROPOSAL · SIMILAR GAMES</span>
          <span class="tiny muted">Saved separately from your notes</span>
        </div>
        <label class="field"><span class="lbl">{{ aiProposalTitle }}</span>
          <textarea rows="14" [(ngModel)]="aiProposal"></textarea></label>
        <button class="btn" (click)="saveAiProposal()">Save AI Proposal</button>
      </div>
    }
    @if (error()) { <div class="msg err">{{error()}}</div> }
  `
})
export class GameResearchTab {
  private store = inject(WorkbenchStore);
  private route = inject(ActivatedRoute);
  readonly id = input<string>('');
  readonly section = this.route.snapshot.routeConfig?.path || '';
  readonly quest = this.section === 'quests';
  readonly hasAiProposal = this.section === 'economy' || this.section === 'guild' || this.section === 'daily-weekly-targets';
  readonly aiProposalTitle = ({
    guild: 'AI Guild Proposal (MU Immortal, Lineage 2M, Lost Ark)',
    economy: 'AI Economy Proposal (MU Immortal, Lineage 2M, Diablo Immortal, PoE)',
    'daily-weekly-targets': 'AI Daily / Weekly Targets Proposal (MU Immortal, Lineage 2M, Diablo Immortal, Lost Ark)'
  } as Record<string, string>)[this.section] || 'AI Proposal';
  readonly table = this.quest || this.section === 'pots';
  readonly title = ({quests:'Quests', pots:'Pots', 'currency-system':'Currency System', economy:'Economy', guild:'Guild', leaderboard:'Leaderboard', 'daily-weekly-targets':'Daily / Weekly Targets', 'daily-engagement':'Daily Engagement'} as Record<string,string>)[this.section];
  readonly group = 'Research: ' + this.section;
  readonly entries = signal<TypeEntry[]>([]);
  readonly rows = computed(() => this.entries().filter(x => x.group === this.group && x.name !== '__notes__' && x.name !== '__ai_proposal__'));
  readonly error = signal('');
  name = ''; description = ''; fact = ''; notes = ''; aiProposal = ''; editing: TypeEntry | null = null;
  constructor() { effect(() => { const id = Number(this.id()); untracked(() => this.load(id)); }); }
  async load(id: number) {
    try { const all = await this.store.types(id); this.entries.set(all);
      this.notes = all.find(x => x.group === this.group && x.name === '__notes__')?.description || '';
      this.aiProposal = all.find(x => x.group === this.group && x.name === '__ai_proposal__')?.description || '';
    } catch (e) { this.error.set((e as Error).message); }
  }
  decode(value: string): {description:string, fact:string} {
    try { return JSON.parse(value); } catch { return {description:value, fact:''}; }
  }
  edit(row: TypeEntry) { this.editing = row; this.name = row.name; const d = this.decode(row.description); this.description = d.description; this.fact = d.fact; }
  clear() { this.editing = null; this.name = ''; this.description = ''; this.fact = ''; }
  async saveRow() {
    try {
      const data = {group:this.group, name:this.name, description:JSON.stringify({description:this.description, fact:this.fact})};
      if (this.editing) await this.store.updateType(this.editing.id,data);
      else await this.store.createType(Number(this.id()),data);
      this.clear(); await this.load(Number(this.id())); this.error.set('');
    } catch (e) { this.error.set((e as Error).message); }
  }
  async remove(row: TypeEntry) {
    if (!confirm('Delete ' + row.name + '?')) return;
    try { await this.store.deleteType(row.id); await this.load(Number(this.id())); }
    catch(e) { this.error.set((e as Error).message); }
  }
  async saveNotes() {
    try {
      const existing = this.entries().find(x => x.group === this.group && x.name === '__notes__');
      const data = {group:this.group, name:'__notes__', description:this.notes};
      if (existing) await this.store.updateType(existing.id,data);
      else await this.store.createType(Number(this.id()),data);
      this.error.set('');
      await this.load(Number(this.id()));
    } catch(e) { this.error.set((e as Error).message); }
  }
  async saveAiProposal() {
    try {
      const existing = this.entries().find(x => x.group === this.group && x.name === '__ai_proposal__');
      const data = {group:this.group, name:'__ai_proposal__', description:this.aiProposal};
      if (existing) await this.store.updateType(existing.id,data);
      else await this.store.createType(Number(this.id()),data);
      this.error.set('');
      await this.load(Number(this.id()));
    } catch(e) { this.error.set((e as Error).message); }
  }
}
