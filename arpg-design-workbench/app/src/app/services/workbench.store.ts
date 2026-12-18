import { Injectable, computed, signal } from '@angular/core';
import Core from '../core/workbench-core';

// The pure core is plain JS (unit-tested in Node). It returns plain objects, so it is typed loosely here.
const C: any = Core;
const Model = C.Model, Scoring = C.Scoring, Conflicts = C.Conflicts, Prompt = C.Prompt;

export const STORE_KEY = 'arpgwb.state.v1';

export type Flag = 'subjective' | 'verified';
export interface Dimension { note: string; score: number | null; sourceUrl: string; flag: Flag; }
export interface Fact { id: string; title: string; note: string; sourceUrl: string; flag: Flag; }
export interface Game {
  id: string; name: string; link: string; platforms: string[]; releaseYear: number | null;
  status: string; sample?: boolean; notes?: string; lastUpdated: string | null;
  dimensions: Record<string, Dimension>; topics?: Record<string, Fact[]>;
}
export interface Note { id: string; title: string; body: string; updated: string; }
export interface Item { id: string; name: string; type: string; notes: string; }
export interface Config {
  platform: string; upgradeRisk: number; tradeFreedom: number; autoPlay: number;
  monetization: number; campaignSpeed: number; endgameDepth: number;
}
export interface MyGame { name: string; pitch: string; config: Config; items: Item[]; plans: Note[]; strategies: Note[]; notes: Note[]; }
export interface WorkbenchState {
  schema: string; version: number; references: Game[]; myGame: MyGame; weights: Record<string, number>;
  selectedRefs: string[]; ideas: string; promptCategory: string; promptExamples: number;
  seededResearch: string[]; seededTopics: boolean;
}
export interface Derived {
  ranking: any[]; conflicts: any[]; recs: any[]; risks: any[]; profile: Record<string, number>; selected: string[];
}

const nowIso = () => new Date().toISOString();

// Fill optional parts missing from an older or partial saved state (same rules as the single-file app).
function fill(obj: any): WorkbenchState {
  const d = Model.defaultState(nowIso());
  let refs: Game[] = Model.dropSamples(obj.references);
  const sd = Model.seedResearched(refs, obj.seededResearch, nowIso());
  refs = sd.references;
  if (!obj.seededTopics) {
    const t = Model.researchedTopics();
    refs.forEach((r: Game) => { if (!r.topics && t[r.id]) r.topics = JSON.parse(JSON.stringify(t[r.id])); });
  }
  return {
    schema: Model.SCHEMA, version: Model.VERSION, references: refs, seededResearch: sd.seeded, seededTopics: true,
    myGame: obj.myGame || d.myGame, weights: obj.weights || d.weights, selectedRefs: obj.selectedRefs || [],
    ideas: typeof obj.ideas === 'string' ? obj.ideas : '',
    promptCategory: Prompt.CATEGORIES.indexOf(obj.promptCategory) >= 0 ? obj.promptCategory : 'Items',
    promptExamples: typeof obj.promptExamples === 'number' && obj.promptExamples >= 0 ? obj.promptExamples : Prompt.DEFAULT_EXAMPLES
  };
}

function uid(prefix: string): string {
  return prefix + '-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
}

// Everything except status and lastUpdated: decides whether a save counts as an edit.
function contentOf(g: Game): string {
  return JSON.stringify(Object.assign({}, g, { status: null, lastUpdated: null }));
}

@Injectable({ providedIn: 'root' })
export class WorkbenchStore {
  readonly storageOk = signal(true);
  readonly state = signal<WorkbenchState>(this.load());

  readonly references = computed(() => this.state().references);
  readonly myGame = computed(() => this.state().myGame);
  readonly categories: string[] = Prompt.CATEGORIES;
  readonly dimensions: any[] = Model.DIMENSIONS;
  readonly sliders: any[] = Model.SLIDERS;
  readonly weightKeys: string[] = Model.WEIGHT_KEYS;
  readonly topics: any[] = Model.TOPICS;
  readonly itemTypes: string[] = Model.ITEM_TYPES;
  readonly statuses: string[] = Model.STATUSES;
  readonly flags: string[] = Model.FLAGS;
  readonly platforms: string[] = Model.TARGET_PLATFORMS;

  readonly derived = computed<Derived>(() => {
    const s = this.state(), cfg = s.myGame.config;
    const ranking = Scoring.rank(cfg, s.references, s.weights);
    const conflicts = Conflicts.evaluate(cfg);
    const recs = Conflicts.recommend(cfg, { ranking });
    return {
      ranking, conflicts, recs,
      risks: conflicts.concat(recs).slice(0, 2),
      profile: Scoring.profileFromParams(cfg),
      selected: Prompt.selectedIds(s, ranking)
    };
  });

  gameById(id: string): Game | undefined {
    return this.state().references.find(r => r.id === id);
  }

  // ---- Games: create, update, delete ----
  addGame(name: string, link: string): Game {
    const s = this.state();
    const game: Game = Model.makeReference(name, link, s.references.map(r => r.id), nowIso());
    this.commit({ ...s, references: [...s.references, game] });
    return game;
  }

  // Merges a patch into a game. Content changes on a game whose status was not picked by the user become "user-edited".
  saveGame(id: string, patch: Partial<Game>): void {
    const s = this.state();
    const before = s.references.find(r => r.id === id);
    if (!before) return;
    const next: Game = { ...before, ...patch };
    const changed = contentOf(before) !== contentOf(next);
    if (changed && (patch.status === undefined || patch.status === before.status)) next.status = 'user-edited';
    if (changed || next.status !== before.status) next.lastUpdated = nowIso();
    this.commit({ ...s, references: s.references.map(r => (r.id === id ? next : r)) });
  }

  deleteGame(id: string): void {
    const s = this.state();
    this.commit({ ...s, references: s.references.filter(r => r.id !== id), selectedRefs: s.selectedRefs.filter(x => x !== id) });
  }

  // ---- Sourced topic facts (heroes, items, upgrades, potions) ----
  addFact(gameId: string, topic: string, fact: Omit<Fact, 'id'>): void {
    const g = this.gameById(gameId);
    if (!g) return;
    const list = [...((g.topics && g.topics[topic]) || []), { id: uid('fact'), ...fact }];
    this.saveGame(gameId, { topics: { ...(g.topics || Model.emptyTopics()), [topic]: list }, lastUpdated: nowIso() });
  }

  deleteFact(gameId: string, topic: string, factId: string): void {
    const g = this.gameById(gameId);
    if (!g || !g.topics) return;
    const list = (g.topics[topic] || []).filter(f => f.id !== factId);
    this.saveGame(gameId, { topics: { ...g.topics, [topic]: list }, lastUpdated: nowIso() });
  }

  // ---- My game ----
  patchMyGame(patch: Partial<MyGame>): void {
    const s = this.state();
    this.commit({ ...s, myGame: { ...s.myGame, ...patch } });
  }

  setConfig(key: keyof Config, value: any): void {
    const s = this.state();
    this.commit({ ...s, myGame: { ...s.myGame, config: { ...s.myGame.config, [key]: value } } });
  }

  saveItem(item: Item): void {
    const g = this.myGame();
    const exists = g.items.some(i => i.id === item.id);
    const items = exists ? g.items.map(i => (i.id === item.id ? item : i)) : [...g.items, { ...item, id: item.id || uid('item') }];
    this.patchMyGame({ items });
  }

  deleteItem(id: string): void {
    this.patchMyGame({ items: this.myGame().items.filter(i => i.id !== id) });
  }

  addNote(key: 'plans' | 'strategies' | 'notes', title: string, body: string): void {
    const note: Note = { id: uid(key), title: title.trim() || '(untitled)', body, updated: nowIso() };
    this.patchMyGame({ [key]: [note, ...this.myGame()[key]] } as Partial<MyGame>);
  }

  updateNote(key: 'plans' | 'strategies' | 'notes', id: string, patch: Partial<Note>): void {
    const list = this.myGame()[key].map(n => (n.id === id ? { ...n, ...patch, updated: nowIso() } : n));
    this.patchMyGame({ [key]: list } as Partial<MyGame>);
  }

  deleteNote(key: 'plans' | 'strategies' | 'notes', id: string): void {
    this.patchMyGame({ [key]: this.myGame()[key].filter(n => n.id !== id) } as Partial<MyGame>);
  }

  // ---- Weights, selection, prompt, ideas ----
  setWeight(key: string, value: number): void {
    const s = this.state();
    this.commit({ ...s, weights: { ...s.weights, [key]: value } });
  }

  resetWeights(): void {
    this.commit({ ...this.state(), weights: Model.defaultWeights() });
  }

  toggleSelectedRef(id: string, on: boolean): void {
    const s = this.state();
    const cur = s.selectedRefs.filter(x => x !== id);
    this.commit({ ...s, selectedRefs: on ? [...cur, id] : cur });
  }

  clearSelectedRefs(): void {
    this.commit({ ...this.state(), selectedRefs: [] });
  }

  setIdeas(text: string): void {
    this.commit({ ...this.state(), ideas: text });
  }

  setPromptCategory(c: string): void {
    this.commit({ ...this.state(), promptCategory: c });
  }

  setPromptExamples(n: number): void {
    this.commit({ ...this.state(), promptExamples: n });
  }

  // ---- Data: export, import, reset ----
  exportJson(): string {
    return JSON.stringify(this.state(), null, 2);
  }

  importText(text: string): { ok: boolean; errors: string[]; count?: number } {
    const res = Model.parseImport(text);
    if (!res.ok) return { ok: false, errors: res.errors };
    const v = res.value, s = this.state();
    const next: WorkbenchState = {
      schema: Model.SCHEMA, version: Model.VERSION, references: Model.dropSamples(v.references),
      seededResearch: Model.RESEARCHED_IDS.slice(), seededTopics: true,
      myGame: v.myGame || s.myGame, weights: v.weights || s.weights,
      selectedRefs: v.selectedRefs || [], ideas: typeof v.ideas === 'string' ? v.ideas : s.ideas,
      promptCategory: s.promptCategory, promptExamples: s.promptExamples
    };
    this.commit(next);
    return { ok: true, errors: [], count: next.references.length };
  }

  reset(): void {
    try { localStorage.removeItem(STORE_KEY); } catch { /* storage unavailable */ }
    this.commit(Model.defaultState(nowIso()));
  }

  // ---- internals ----
  private commit(next: WorkbenchState): void {
    this.state.set(next);
    this.save();
  }

  private load(): WorkbenchState {
    try {
      const raw = localStorage.getItem(STORE_KEY);
      if (raw) {
        const obj = JSON.parse(raw), v = Model.validateState(obj);
        if (v.ok) return fill(obj);
        console.warn('Saved state invalid, using defaults', v.errors);
      }
    } catch (e) {
      this.storageOk.set(false);
    }
    return Model.defaultState(nowIso());
  }

  private save(): void {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(this.state()));
      this.storageOk.set(true);
    } catch {
      this.storageOk.set(false);
    }
  }
}
