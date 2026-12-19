import { Injectable, inject, signal } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';

// Data lives in the embedded SQLite database behind the API (server/data/workbench.db).
export const STATUSES = ['not researched', 'researched', 'user-edited'];
export const PRIMARY_ATTRIBUTES = ['STR', 'AGI', 'DEX', 'VIT', 'INT', 'UNI'];

export interface Game {
  id: number; name: string; link: string; platforms: string[]; releaseYear: number | null;
  status: string; notes: string; lastUpdated: string;
}
export interface GameInput {
  name: string; link: string; platforms: string[]; releaseYear: number | null; status: string; notes: string;
}
export interface Hero {
  id: number; gameId: number; name: string; heroClass: string; description: string;
  primaryAttribute: string; lastUpdated: string;
}
export interface HeroInput { name: string; heroClass: string; description: string; primaryAttribute: string; }
export interface ItemPage { total: number; page: number; size: number; items: Item[]; }

export interface Item {
  id: number; gameId: number; heroId: number | null; heroName: string | null; name: string;
  description: string; dmgMin: number; dmgMax: number; options: string; lastUpdated: string;
}
export interface ItemInput {
  name: string; heroId: number | null; description: string; dmgMin: number; dmgMax: number; options: string;
}

export interface Skill {
  id: number; gameId: number; heroId: number | null; heroName: string | null; name: string;
  description: string; iconUrl: string; sourceUrl: string; lastUpdated: string;
}
export interface SkillInput { name: string; heroId: number | null; description: string; }
export interface TypeEntry {
  id: number; gameId: number; group: string; name: string; description: string; lastUpdated: string;
}
export interface TypeInput { group: string; name: string; description: string; }

export interface PvpMode {
  id: number; gameId: number; name: string; whoCanAttack: string; description: string; source: string; lastUpdated: string;
}
export interface PvpModeInput { name: string; whoCanAttack: string; description: string; source: string; }

export interface StatProgress {
  id: number; gameId: number; heroId: number | null; heroClass: string; level: number;
  statName: string; statValue: number; lastUpdated: string;
}
export interface StatProgressInput {
  heroId: number | null; heroClass: string; level: number; statName: string; statValue: number;
}

export interface TalentNode {
  id: number; gameId: number; heroClass: string; nodeId: string; name: string;
  description: string; x: number; y: number; type: string;
  statModifiers: any[]; isStarting: boolean; lastUpdated: string;
}
export interface TalentNodeInput {
  nodeId: string; name: string; description: string; x: number; y: number;
  type: string; statModifiers: any[]; isStarting: boolean;
}
export interface TalentConnection {
  id: number; gameId: number; heroClass: string; fromNode: string; toNode: string;
  lastUpdated: string;
}
export interface TalentConnectionInput { fromNode: string; toNode: string; }

@Injectable({ providedIn: 'root' })
export class WorkbenchStore {
  private readonly http = inject(HttpClient);

  readonly games = signal<Game[]>([]);
  readonly loaded = signal(false);
  readonly statuses = STATUSES;
  readonly attributes = PRIMARY_ATTRIBUTES;

  gameById(id: number): Game | undefined {
    return this.games().find(g => g.id === id);
  }

  async refresh(): Promise<void> {
    this.games.set(await this.call<Game[]>('GET', '/api/games'));
    this.loaded.set(true);
  }

  // ---- Games ----
  async addGame(input: GameInput): Promise<Game> {
    const game = await this.call<Game>('POST', '/api/games', input);
    await this.refresh();
    return game;
  }

  async updateGame(id: number, input: GameInput): Promise<void> {
    await this.call<Game>('PUT', `/api/games/${id}`, input);
    await this.refresh();
  }

  async deleteGame(id: number): Promise<void> {
    await this.call<null>('DELETE', `/api/games/${id}`);
    await this.refresh();
  }

  async copyGame(id: number): Promise<Game> {
    const game = await this.call<Game>('POST', `/api/games/${id}/copy`);
    await this.refresh();
    return game;
  }

  // ---- Heroes ----
  heroes(gameId: number): Promise<Hero[]> {
    return this.call<Hero[]>('GET', `/api/games/${gameId}/heroes`);
  }

  createHero(gameId: number, input: HeroInput): Promise<Hero> {
    return this.call<Hero>('POST', `/api/games/${gameId}/heroes`, input);
  }

  updateHero(id: number, input: HeroInput): Promise<Hero> {
    return this.call<Hero>('PUT', `/api/heroes/${id}`, input);
  }

  deleteHero(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/heroes/${id}`);
  }

  // ---- Items ----
  items(gameId: number): Promise<Item[]> {
    return this.call<Item[]>('GET', `/api/games/${gameId}/items`);
  }

  // One page of items: search text, optional hero ("none" for no hero), page from 0, size 10 to 200.
  itemsPage(gameId: number, opts: { q: string; hero: string; page: number; size: number }): Promise<ItemPage> {
    const p = new URLSearchParams({ page: String(opts.page), size: String(opts.size) });
    if (opts.q.trim()) p.set('q', opts.q.trim());
    if (opts.hero) p.set('hero', opts.hero);
    return this.call<ItemPage>('GET', `/api/games/${gameId}/items/page?${p.toString()}`);
  }

  createItem(gameId: number, input: ItemInput): Promise<Item> {
    return this.call<Item>('POST', `/api/games/${gameId}/items`, input);
  }

  updateItem(id: number, input: ItemInput): Promise<Item> {
    return this.call<Item>('PUT', `/api/items/${id}`, input);
  }

  deleteItem(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/items/${id}`);
  }

  // ---- Skills ----
  skills(gameId: number): Promise<Skill[]> {
    return this.call<Skill[]>('GET', `/api/games/${gameId}/skills`);
  }

  createSkill(gameId: number, input: SkillInput): Promise<Skill> {
    return this.call<Skill>('POST', `/api/games/${gameId}/skills`, input);
  }

  updateSkill(id: number, input: SkillInput): Promise<Skill> {
    return this.call<Skill>('PUT', `/api/skills/${id}`, input);
  }

  deleteSkill(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/skills/${id}`);
  }

  // ---- Types (damage, armor, magic and other groups) ----
  types(gameId: number): Promise<TypeEntry[]> {
    return this.call<TypeEntry[]>('GET', `/api/games/${gameId}/types`);
  }

  createType(gameId: number, input: TypeInput): Promise<TypeEntry> {
    return this.call<TypeEntry>('POST', `/api/games/${gameId}/types`, input);
  }

  updateType(id: number, input: TypeInput): Promise<TypeEntry> {
    return this.call<TypeEntry>('PUT', `/api/types/${id}`, input);
  }

  deleteType(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/types/${id}`);
  }

  // ---- PvP modes (who can attack whom) ----
  pvpModes(gameId: number): Promise<PvpMode[]> {
    return this.call<PvpMode[]>('GET', `/api/games/${gameId}/pvp-modes`);
  }

  createPvpMode(gameId: number, input: PvpModeInput): Promise<PvpMode> {
    return this.call<PvpMode>('POST', `/api/games/${gameId}/pvp-modes`, input);
  }

  updatePvpMode(id: number, input: PvpModeInput): Promise<PvpMode> {
    return this.call<PvpMode>('PUT', `/api/pvp-modes/${id}`, input);
  }

  deletePvpMode(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/pvp-modes/${id}`);
  }

  // ---- Stat Progress (per hero class, per level) ----
  statProgress(gameId: number, heroClass?: string): Promise<StatProgress[]> {
    const url = heroClass
      ? `/api/games/${gameId}/stat-progress?heroClass=${encodeURIComponent(heroClass)}`
      : `/api/games/${gameId}/stat-progress`;
    return this.call<StatProgress[]>('GET', url);
  }

  createStatProgress(gameId: number, input: StatProgressInput): Promise<StatProgress> {
    return this.call<StatProgress>('POST', `/api/games/${gameId}/stat-progress`, input);
  }

  updateStatProgress(id: number, input: StatProgressInput): Promise<StatProgress> {
    return this.call<StatProgress>('PUT', `/api/stat-progress/${id}`, input);
  }

  deleteStatProgress(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/stat-progress/${id}`);
  }

  // ---- Talent Tree (per hero class) ----
  // Without a class, returns every node of the game (the tab filters by class itself).
  talentNodes(gameId: number): Promise<TalentNode[]> {
    return this.call<TalentNode[]>('GET', `/api/games/${gameId}/talent-nodes`);
  }

  createTalentNode(gameId: number, heroClass: string, input: TalentNodeInput): Promise<TalentNode> {
    return this.call<TalentNode>('POST', `/api/games/${gameId}/talent-nodes?heroClass=${encodeURIComponent(heroClass)}`, input);
  }

  updateTalentNode(id: number, input: TalentNodeInput): Promise<TalentNode> {
    return this.call<TalentNode>('PUT', `/api/talent-nodes/${id}`, input);
  }

  deleteTalentNode(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/talent-nodes/${id}`);
  }

  talentConnections(gameId: number): Promise<TalentConnection[]> {
    return this.call<TalentConnection[]>('GET', `/api/games/${gameId}/talent-connections`);
  }

  deleteTalentConnection(id: number): Promise<null> {
    return this.call<null>('DELETE', `/api/talent-connections/${id}`);
  }

  createTalentConnection(gameId: number, heroClass: string, input: TalentConnectionInput): Promise<TalentConnection> {
    return this.call<TalentConnection>('POST', `/api/games/${gameId}/talent-connections?heroClass=${encodeURIComponent(heroClass)}`, input);
  }

  deleteAllTalentConnections(gameId: number, heroClass: string): Promise<null> {
    return this.call<null>('DELETE', `/api/games/${gameId}/talent-connections?heroClass=${encodeURIComponent(heroClass)}`);
  }

  // Server messages (validation errors) are shown as they are; a network failure gets a plain message.
  private async call<T>(method: string, url: string, body?: unknown): Promise<T> {
    try {
      return await firstValueFrom(this.http.request<T>(method, url, { body }));
    } catch (e) {
      const errors = (e as HttpErrorResponse).error?.errors;
      throw new Error(Array.isArray(errors) ? errors.join(' ') : 'Cannot reach the workbench server. Is the API running?');
    }
  }
}
