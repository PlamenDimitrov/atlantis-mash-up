import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Hero, Skill, SkillInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

// Skills of one game: name, description and the hero the skill belongs to. Add and edit happen in a popup form.
@Component({
  selector: 'app-game-skills',
  imports: [FormsModule],
  template: `
    <div class="row between" style="margin-bottom:10px">
      <div class="row">
        <h2 style="margin:0">Skills</h2>
        <span class="tiny muted">{{ rows().length }} of {{ skills().length }} skills</span>
      </div>
      <button class="btn" id="addSkill" (click)="openNew()">+ Add skill</button>
    </div>

    <input type="search" placeholder="Search skill, hero or description" aria-label="Search skills" style="margin-bottom:12px"
      [ngModel]="query()" (ngModelChange)="query.set($event)">

    <div class="card" style="padding:0 14px">
      <div class="table-wrap">
        <table class="data stack" id="skillsTable">
          <thead><tr><th>Icon</th><th>Skill</th><th>Hero</th><th>Description</th><th></th></tr></thead>
          <tbody>
            @for (s of rows(); track s.id) {
              <tr [attr.data-skill]="s.id">
                <td data-label="Icon">
                  @if (s.iconUrl) { <img [src]="s.iconUrl" alt="" width="40" height="40" loading="lazy" style="border-radius:6px"> }
                </td>
                <td data-label="Skill"><b>{{ s.name }}</b>
                  @if (s.sourceUrl) { <div class="tiny"><a [href]="s.sourceUrl" target="_blank" rel="noopener">source</a></div> }
                </td>
                <td data-label="Hero">{{ s.heroName || '–' }}</td>
                <td data-label="Description" class="small" style="display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden">{{ s.description || '–' }}</td>
                <td class="actions-cell">
                  <div class="row" style="justify-content:flex-end">
                    <button class="btn small ghost" (click)="edit(s)">Edit</button>
                    <button class="btn small danger" (click)="remove(s)">Delete</button>
                  </div>
                </td>
              </tr>
            } @empty {
              <tr><td colspan="5" class="muted">{{ skills().length ? 'No skills match.' : 'No skills yet. Use "+ Add skill".' }}</td></tr>
            }
          </tbody>
        </table>
      </div>
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editing() ? 'Edit skill' : 'New skill'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit skill' : 'New skill' }}</h2>
          <label class="field"><span class="lbl">Name</span>
            <input type="text" [(ngModel)]="draft.name" name="skillName" placeholder="e.g. Mana Break" required></label>
          <label class="field"><span class="lbl">Hero</span>
            <select [(ngModel)]="draft.heroId" name="skillHero">
              <option [ngValue]="null">No hero</option>
              @for (h of heroes(); track h.id) { <option [ngValue]="h.id">{{ h.name }}</option> }
            </select></label>
          <label class="field"><span class="lbl">Description</span>
            <textarea [(ngModel)]="draft.description" name="skillDesc" style="min-height:120px" placeholder="What the skill does…"></textarea></label>

          @if (errors().length) {
            <div class="msg err"><ul>@for (e of errors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="close()">Cancel</button>
            <button type="submit" class="btn" id="saveSkill">{{ editing() ? 'Save skill' : 'Add skill' }}</button>
          </div>
        </form>
      </div>
    }
  `
})
export class GameSkillsTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly heroes = signal<Hero[]>([]);
  readonly skills = signal<Skill[]>([]);
  readonly query = signal('');
  readonly dialogOpen = signal(false);
  readonly editing = signal<Skill | null>(null);
  readonly errors = signal<string[]>([]);
  draft: SkillDraft = blank();

  readonly rows = computed(() => {
    const q = this.query().trim().toLowerCase();
    if (!q) return this.skills();
    return this.skills().filter(s =>
      [s.name, s.heroName ?? '', s.description].join(' ').toLowerCase().includes(q));
  });

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.close(); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      const [heroes, skills] = await Promise.all([this.store.heroes(gid), this.store.skills(gid)]);
      this.heroes.set(heroes);
      this.skills.set(skills);
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  openNew(): void {
    this.editing.set(null);
    this.draft = blank();
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(s: Skill): void {
    this.editing.set(s);
    this.draft = { name: s.name, heroId: s.heroId, description: s.description };
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  close(): void {
    this.dialogOpen.set(false);
    this.editing.set(null);
    this.errors.set([]);
  }

  async save(): Promise<void> {
    const current = this.editing();
    const payload: SkillInput = { name: this.draft.name, heroId: this.draft.heroId, description: this.draft.description };
    try {
      if (current) await this.store.updateSkill(current.id, payload);
      else await this.store.createSkill(this.gameId(), payload);
      this.ui.toast(current ? 'Skill saved' : 'Skill added');
      this.close();
      await this.load(this.gameId());
    } catch (e) {
      this.errors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  remove(s: Skill): void {
    this.ui.confirm('Delete "' + s.name + '"?', 'This removes the skill from the game.', 'Delete', async () => {
      try {
        await this.store.deleteSkill(s.id);
        this.ui.toast('Deleted "' + s.name + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }
}

interface SkillDraft {
  name: string; heroId: number | null; description: string;
}

function blank(): SkillDraft {
  return { name: '', heroId: null, description: '' };
}
