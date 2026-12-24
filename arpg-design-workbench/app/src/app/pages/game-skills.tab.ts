import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Hero, Skill, SkillInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

interface LevelTier {
  level: number;
  label: string;
  isTradeoff: boolean;
  skills: Skill[];
}

@Component({
  selector: 'app-game-skills',
  imports: [FormsModule],
  template: `
    <div class="sk-wrap">
      <div class="row between" style="gap:10px; align-items:center">
        <div class="sk-seg" role="tablist" aria-label="Skills view">
          <button type="button" role="tab" [attr.aria-selected]="viewMode() === 'by-hero'"
            [class.active]="viewMode() === 'by-hero'" (click)="viewMode.set('by-hero')">
            Skills by Hero
          </button>
          <button type="button" role="tab" [attr.aria-selected]="viewMode() === 'all'"
            [class.active]="viewMode() === 'all'" (click)="viewMode.set('all')">
            All Skills ({{ skills().length }})
          </button>
        </div>
        <button class="btn small" id="addSkill" (click)="openNew()">+ Add skill</button>
      </div>

      @if (viewMode() === 'by-hero') {
        @if (heroes().length) {
          <div class="sk-hero-bar">
            @for (h of heroes(); track h.id) {
              <button type="button" class="sk-hero-pill" [class.active]="selectedHeroId() === h.id" (click)="selectedHeroId.set(h.id)">
                <b>{{ h.name }}</b>
                <span class="tiny muted">{{ h.primaryAttribute }} · {{ countForHero(h.id) }} skills</span>
              </button>
            }
          </div>

          @if (selectedHero(); as hero) {
            <div class="card sk-hero-head">
              <div class="row between" style="align-items:flex-start; gap:10px">
                <div class="grow">
                  <div class="row" style="gap:8px; margin-bottom:4px">
                    <h2 style="margin:0">{{ hero.name }}</h2>
                    <span class="badge ue">{{ hero.primaryAttribute }}</span>
                    <span class="badge">{{ activeCountForSelected() }} active · {{ passiveCountForSelected() }} passive</span>
                  </div>
                  @if (hero.description) {
                    <p class="small muted" style="margin:0">{{ hero.description }}</p>
                  }
                </div>
                <button class="btn small ghost" (click)="openNew(hero.id)">+ Add for {{ hero.name }}</button>
              </div>

              @if (hasUnlockTiers()) {
                <div class="sk-rule-strip">
                  <span class="chip"><b>Unlocks:</b> Lv 1 Core → Lv 100 / 200 / 300 / 400 (Choose 1 of 2)</span>
                  <span class="chip"><b>Lv 400 → 700 Grind:</b> Upgrade skills slowly to Max Rank with costly Chrono Skill Tomes (boss/event drops &amp; market)</span>
                </div>
              }
            </div>

            @for (tier of heroTiers(); track tier.level) {
              <section class="sk-tier">
                <div class="sk-tier-head">
                  <div class="row" style="gap:8px">
                    <span class="lvl-badge">Lv {{ tier.level }}</span>
                    <h3 style="margin:0">{{ tier.label }}</h3>
                  </div>
                  @if (tier.isTradeoff) {
                    <span class="tradeoff-tag">TRADEOFF · PICK 1 OF 2</span>
                  } @else {
                    <span class="tiny muted">Always unlocked</span>
                  }
                </div>

                <div class="sk-cards" [class.tradeoff-grid]="tier.isTradeoff && tier.skills.length === 2">
                  @for (s of tier.skills; track s.id) {
                    <article class="card sk-card" [class]="'card sk-card role-' + norm(s.role)">
                      <div class="row between" style="align-items:flex-start; gap:8px; margin-bottom:6px">
                        <div>
                          <div class="row" style="gap:5px; margin-bottom:4px">
                            @if (s.tradeoffChoice) {
                              <span class="choice-pill">{{ s.tradeoffChoice }}</span>
                            }
                            <span class="kind-tag" [class]="'kind-tag ' + norm(s.skillKind)">{{ cap(s.skillKind) }}</span>
                            <span class="role-tag" [class]="'role-tag ' + norm(s.role)">{{ cap(s.role) }}</span>
                          </div>
                          <div class="sk-name">{{ s.name }}</div>
                        </div>
                        <div class="row" style="gap:4px">
                          <button class="btn small ghost" (click)="edit(s)">Edit</button>
                          <button class="btn small danger" (click)="remove(s)">×</button>
                        </div>
                      </div>

                      <p class="small sk-desc">{{ s.description || 'No description yet.' }}</p>

                      <div class="sk-meta">
                        @if (s.cooldownSec > 0) { <span class="mchip">CD {{ s.cooldownSec }}s</span> }
                        @if (s.rangeTiles > 0) { <span class="mchip">Range {{ s.rangeTiles }}t</span> }
                        @if (s.radiusTiles > 0) { <span class="mchip">AoE {{ s.radiusTiles }}t</span> }
                        @if (s.maxRank > 1) { <span class="mchip">Max Rank {{ s.maxRank }}</span> }
                        @if (s.upgradeCost) { <span class="mchip cost">{{ s.upgradeCost }}</span> }
                      </div>
                    </article>
                  }
                </div>
              </section>
            } @empty {
              <div class="card muted">No skills for {{ hero.name }} yet. Click "+ Add for {{ hero.name }}".</div>
            }
          }
        } @else {
          <div class="card muted">No heroes in this game yet. Add heroes first, or switch to "All Skills".</div>
        }
      } @else {
        <div class="row" style="gap:8px">
          <input type="search" placeholder="Search skill, hero, role or description…" aria-label="Search skills" style="flex:1 1 220px"
            [ngModel]="query()" (ngModelChange)="query.set($event)">
          @if (heroes().length) {
            <select aria-label="Filter by hero" style="flex:0 1 180px" [ngModel]="heroFilter()" (ngModelChange)="heroFilter.set($event)">
              <option value="">All heroes</option>
              @for (h of heroes(); track h.id) { <option [value]="h.id">{{ h.name }}</option> }
            </select>
          }
        </div>

        <div class="card" style="padding:0 14px">
          <div class="table-wrap">
            <table class="data stack" id="skillsTable">
              <thead><tr><th>Skill</th><th>Hero</th><th>Unlock / Type</th><th>Description</th><th></th></tr></thead>
              <tbody>
                @for (s of rows(); track s.id) {
                  <tr [attr.data-skill]="s.id">
                    <td data-label="Skill">
                      <div class="row" style="gap:8px">
                        @if (s.iconUrl) { <img [src]="s.iconUrl" alt="" width="34" height="34" loading="lazy" style="border-radius:6px"> }
                        <div>
                          <b>{{ s.name }}</b>
                          @if (s.sourceUrl) { <div class="tiny"><a [href]="s.sourceUrl" target="_blank" rel="noopener">source</a></div> }
                        </div>
                      </div>
                    </td>
                    <td data-label="Hero">{{ s.heroName || '–' }}</td>
                    <td data-label="Unlock / Type">
                      <div class="row" style="gap:4px">
                        <span class="badge">Lv {{ s.unlockLevel }}</span>
                        <span class="kind-tag" [class]="'kind-tag ' + norm(s.skillKind)">{{ cap(s.skillKind) }}</span>
                        @if (s.tradeoffChoice) { <span class="choice-pill">{{ s.tradeoffChoice }}</span> }
                      </div>
                    </td>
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
      }
    </div>

    @if (dialogOpen()) {
      <div class="sheet-backdrop" (click)="close()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editing() ? 'Edit skill' : 'New skill'"
          (click)="$event.stopPropagation()" (ngSubmit)="save()">
          <h2>{{ editing() ? 'Edit skill' : 'New skill' }}</h2>
          <div class="grid two">
            <label class="field"><span class="lbl">Name</span>
              <input type="text" [(ngModel)]="draft.name" name="skillName" placeholder="e.g. Lightning Chain" required></label>
            <label class="field"><span class="lbl">Hero</span>
              <select [(ngModel)]="draft.heroId" name="skillHero">
                <option [ngValue]="null">No hero</option>
                @for (h of heroes(); track h.id) { <option [ngValue]="h.id">{{ h.name }}</option> }
              </select></label>
          </div>
          <div class="grid three">
            <label class="field"><span class="lbl">Unlock Level</span>
              <input type="number" [(ngModel)]="draft.unlockLevel" name="skLvl" min="1" max="9999"></label>
            <label class="field"><span class="lbl">Kind</span>
              <select [(ngModel)]="draft.skillKind" name="skKind">
                <option value="active">Active</option>
                <option value="passive">Passive</option>
                <option value="offhand">Offhand / Summon</option>
              </select></label>
            <label class="field"><span class="lbl">Role</span>
              <select [(ngModel)]="draft.role" name="skRole">
                <option value="offensive">Offensive</option>
                <option value="defensive">Defensive</option>
                <option value="control">Control (CC)</option>
                <option value="buff">Buff / Aura</option>
                <option value="utility">Utility / Mobility</option>
              </select></label>
          </div>
          <div class="grid three">
            <label class="field"><span class="lbl">Tradeoff Slot</span>
              <select [(ngModel)]="draft.tradeoffChoice" name="skChoice">
                <option value="">Core (Always unlocked)</option>
                <option value="Option A">Option A</option>
                <option value="Option B">Option B</option>
              </select></label>
            <label class="field"><span class="lbl">Cooldown (sec)</span>
              <input type="number" step="0.1" [(ngModel)]="draft.cooldownSec" name="skCd" min="0"></label>
            <label class="field"><span class="lbl">Max Rank</span>
              <input type="number" [(ngModel)]="draft.maxRank" name="skRank" min="1" max="100"></label>
          </div>
          <div class="grid two">
            <label class="field"><span class="lbl">Range (tiles)</span>
              <input type="number" step="0.5" [(ngModel)]="draft.rangeTiles" name="skRange" min="0"></label>
            <label class="field"><span class="lbl">AoE Radius (tiles)</span>
              <input type="number" step="0.5" [(ngModel)]="draft.radiusTiles" name="skRadius" min="0"></label>
          </div>
          <label class="field"><span class="lbl">Upgrade Resource / Cost Note</span>
            <input type="text" [(ngModel)]="draft.upgradeCost" name="skCost" placeholder="e.g. Chrono Skill Tomes + Gold (long grind)"></label>
          <label class="field"><span class="lbl">Description (how it works)</span>
            <textarea [(ngModel)]="draft.description" name="skillDesc" style="min-height:110px" placeholder="What the skill does, scaling, stacking rules…"></textarea></label>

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
  `,
  styles: `
    .sk-wrap { display: flex; flex-direction: column; gap: 14px; }
    .sk-seg { display: inline-flex; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 3px; gap: 3px; }
    .sk-seg button { border: 0; background: transparent; color: var(--muted); font: inherit; font-size: 13.5px; font-weight: 700; padding: 7px 14px; border-radius: 9px; cursor: pointer; }
    .sk-seg button.active { background: var(--accent); color: var(--accent-ink); }
    .sk-hero-bar { display: flex; flex-wrap: wrap; gap: 8px; }
    .sk-hero-pill { display: flex; flex-direction: column; align-items: flex-start; gap: 1px; padding: 8px 14px; border-radius: 12px; border: 1px solid var(--line); background: var(--panel); color: var(--text); cursor: pointer; font: inherit; min-width: 118px; transition: border-color .15s; }
    .sk-hero-pill:hover { border-color: var(--accent); }
    .sk-hero-pill.active { border-color: var(--accent); background: var(--accent-soft); }
    .sk-hero-head { background: linear-gradient(135deg, var(--panel) 0%, var(--accent-soft) 100%); }
    .sk-rule-strip { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
    .sk-tier { display: flex; flex-direction: column; gap: 10px; }
    .sk-tier-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; padding-bottom: 5px; border-bottom: 2px solid var(--line); }
    .lvl-badge { display: inline-block; font-size: 12px; font-weight: 800; padding: 3px 9px; border-radius: 8px; background: var(--accent); color: var(--accent-ink); }
    .tradeoff-tag { font-size: 11px; font-weight: 800; letter-spacing: .05em; padding: 3px 9px; border-radius: 999px; background: var(--rec-soft); color: var(--rec); }
    .sk-cards { display: grid; grid-template-columns: 1fr; gap: 12px; }
    @media (min-width: 720px) { .sk-cards.tradeoff-grid { grid-template-columns: 1fr 1fr; } }
    .sk-card { border-left: 4px solid var(--line); display: flex; flex-direction: column; justify-content: space-between; }
    .sk-card.role-offensive { border-left-color: var(--high); }
    .sk-card.role-defensive { border-left-color: var(--low); }
    .sk-card.role-control { border-left-color: var(--rec); }
    .sk-card.role-buff { border-left-color: var(--accent); }
    .sk-card.role-utility { border-left-color: var(--med); }
    .sk-name { font-size: 16px; font-weight: 800; line-height: 1.25; }
    .sk-desc { margin: 0 0 10px; line-height: 1.5; white-space: pre-line; }
    .sk-meta { display: flex; flex-wrap: wrap; gap: 6px; padding-top: 8px; border-top: 1px solid var(--line); }
    .mchip { font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: 6px; background: var(--bg); border: 1px solid var(--line); color: var(--muted); }
    .mchip.cost { color: var(--med); border-color: var(--med); background: var(--med-soft); }
    .choice-pill { font-size: 11px; font-weight: 800; padding: 2px 7px; border-radius: 6px; background: var(--rec-soft); color: var(--rec); }
    .kind-tag { font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 6px; background: var(--bg); color: var(--muted); border: 1px solid var(--line); }
    .kind-tag.active { background: var(--accent-soft); color: var(--accent); border-color: transparent; }
    .role-tag { font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 6px; }
    .role-tag.offensive { background: var(--high-soft); color: var(--high); }
    .role-tag.defensive { background: var(--low-soft); color: var(--low); }
    .role-tag.control { background: var(--rec-soft); color: var(--rec); }
    .role-tag.buff { background: var(--accent-soft); color: var(--accent); }
    .role-tag.utility { background: var(--med-soft); color: var(--med); }
  `
})
export class GameSkillsTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly heroes = signal<Hero[]>([]);
  readonly skills = signal<Skill[]>([]);
  readonly viewMode = signal<'by-hero' | 'all'>('by-hero');
  readonly selectedHeroId = signal<number | null>(null);
  readonly query = signal('');
  readonly heroFilter = signal('');
  readonly dialogOpen = signal(false);
  readonly editing = signal<Skill | null>(null);
  readonly errors = signal<string[]>([]);
  draft: SkillDraft = blank();

  readonly selectedHero = computed(() => {
    const hid = this.selectedHeroId();
    return this.heroes().find(h => h.id === hid) ?? this.heroes()[0] ?? null;
  });

  readonly selectedHeroSkills = computed(() => {
    const h = this.selectedHero();
    if (!h) return [];
    return this.skills().filter(s => s.heroId === h.id);
  });

  readonly activeCountForSelected = computed(() =>
    this.selectedHeroSkills().filter(s => this.norm(s.skillKind) === 'active').length);
  readonly passiveCountForSelected = computed(() =>
    this.selectedHeroSkills().filter(s => this.norm(s.skillKind) !== 'active').length);
  readonly hasUnlockTiers = computed(() =>
    this.selectedHeroSkills().some(s => s.unlockLevel >= 100 || !!s.tradeoffChoice));

  readonly heroTiers = computed<LevelTier[]>(() => {
    const byLvl = new Map<number, Skill[]>();
    for (const s of this.selectedHeroSkills()) {
      const lvl = s.unlockLevel || 1;
      const arr = byLvl.get(lvl) ?? [];
      arr.push(s);
      byLvl.set(lvl, arr);
    }
    return Array.from(byLvl.entries())
      .sort((a, b) => a[0] - b[0])
      .map(([level, list]) => {
        const isTradeoff = list.some(x => !!x.tradeoffChoice) || (level >= 100 && list.length === 2);
        const label = level === 1 ? 'Core Starting Kit' : `Level ${level} Milestone`;
        return { level, label, isTradeoff, skills: list };
      });
  });

  readonly rows = computed(() => {
    const q = this.query().trim().toLowerCase();
    const hf = this.heroFilter();
    return this.skills().filter(s => {
      if (hf && String(s.heroId ?? '') !== hf) return false;
      if (!q) return true;
      return [s.name, s.heroName ?? '', s.role, s.skillKind, s.tradeoffChoice, s.description].join(' ').toLowerCase().includes(q);
    });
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
      if (heroes.length) {
        const current = this.selectedHeroId();
        if (!current || !heroes.some(h => h.id === current)) this.selectedHeroId.set(heroes[0].id);
      } else {
        this.selectedHeroId.set(null);
        this.viewMode.set('all');
      }
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  countForHero(heroId: number): number { return this.skills().filter(s => s.heroId === heroId).length; }
  norm(v: string): string { return (v || '').trim().toLowerCase(); }
  cap(v: string): string { return v ? v[0].toUpperCase() + v.slice(1) : ''; }

  openNew(heroId?: number): void {
    this.editing.set(null);
    this.draft = blank(heroId ?? this.selectedHero()?.id ?? null);
    this.errors.set([]);
    this.dialogOpen.set(true);
  }

  edit(s: Skill): void {
    this.editing.set(s);
    this.draft = {
      name: s.name, heroId: s.heroId, description: s.description,
      unlockLevel: s.unlockLevel, skillKind: s.skillKind, role: s.role,
      tradeoffChoice: s.tradeoffChoice, cooldownSec: s.cooldownSec,
      rangeTiles: s.rangeTiles, radiusTiles: s.radiusTiles,
      maxRank: s.maxRank, upgradeCost: s.upgradeCost
    };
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
    const payload: SkillInput = { ...this.draft };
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
  unlockLevel: number; skillKind: string; role: string; tradeoffChoice: string;
  cooldownSec: number; rangeTiles: number; radiusTiles: number; maxRank: number; upgradeCost: string;
}

function blank(heroId: number | null = null): SkillDraft {
  return {
    name: '', heroId, description: '', unlockLevel: 1, skillKind: 'active', role: 'offensive',
    tradeoffChoice: '', cooldownSec: 0, rangeTiles: 0, radiusTiles: 0, maxRank: 10,
    upgradeCost: 'Chrono Skill Tomes + Gold'
  };
}
