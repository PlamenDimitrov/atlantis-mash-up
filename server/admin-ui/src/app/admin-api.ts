import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';

export interface GameMap {
  id: number;
  name: string;
}

export interface Meta {
  maps: GameMap[];
  heroClasses: string[];
  maxHeroes: number;
  inventoryWidth: number;
  inventoryHeight: number;
}

export interface Position {
  level?: number;
  mapId: number;
  tileX: number;
  tileY: number;
}

export interface NewHero extends Position {
  level: number;
  name: string;
  heroClass: string;
}

export interface Stats {
  maxHp: number;
  hp: number;
  maxMana: number;
  mana: number;
  strength: number;
  agility: number;
  energy: number;
}

export interface Hero extends NewHero, Stats {
  id: number;
  slot: number;
  /** null when not in the world, else the transport in use. */
  online: string | null;
}

export type Slot = 'HELM' | 'ARMOR' | 'GLOVES' | 'PANTS' | 'BOOTS' | 'WEAPON' | 'OFFHAND' | 'POTION';

export interface Item {
  id: number;
  code: string;
  name: string;
  description: string;
  /** null: every hero can use it (potions). */
  heroClass: string | null;
  slot: Slot;
  /** 0 is the basic clothes every hero wears: never equipped. */
  grade: number;
  /** Cells it takes in the inventory grid. */
  width: number;
  height: number;
  equippable: boolean;
  /** Changes with every new picture, so the browser loads the new one. */
  imageVersion: number;
}

/** One item a hero owns: its own id, and the item type it is an instance of. */
export interface Carried {
  id: number;
  itemId: number;
  equipped: boolean;
  quantity: number;
  /** Top left cell in the inventory grid; null while worn. */
  x: number | null;
  y: number | null;
}

export interface SkillRank {
  rank: number;
  cooldownMs: number;
  damageMultiplier: number;
  /** Hundredths of a tile. */
  castRangeCentitiles: number;
  effectRadiusCentitiles: number;
  heroes: string[];
}

export interface Skill {
  id: number;
  code: string;
  name: string;
  heroClass: string;
  ranks: SkillRank[];
}

export interface Mob {
  id: number;
  code: string;
  name: string;
  region: string;
  level: number;
  maxHp: number;
  armor: number;
  dmgMin: number;
  dmgMax: number;
  hitChance: number;
  attackSpeed: number;
  attackRange: number;
  mapId: number;
  spawnX: number;
  spawnY: number;
  spawnRadius: number;
  spawnCount: number;
  respawnSeconds: number;
  /** How many of this mob stand in the world right now. */
  alive: number;
  goldMax: number;
  expReward: number;
}

/** Somebody on a map: a player ("ONLINE"), a "BOT", or a hero nobody plays ("OFFLINE"). */
export interface Figure {
  id: number;
  name: string;
  heroClass: string;
  mapId: number;
  x: number;
  y: number;
  kind: 'ONLINE' | 'BOT' | 'OFFLINE';
}

export interface MobFigure {
  id: number;
  typeId: number;
  mapId: number;
  x: number;
  y: number;
  hp: number;
  maxHp: number;
  alive: boolean;
}

export interface User {
  id: number;
  username: string;
  createdAt: string;
  heroes: Hero[];
}

@Injectable({ providedIn: 'root' })
export class AdminApi {
  private readonly http = inject(HttpClient);
  private readonly base = '/admin/api';

  meta = () => this.http.get<Meta>(`${this.base}/meta`);
  users = () => this.http.get<User[]>(`${this.base}/users`);
  addUser = (username: string, password: string) =>
    this.http.post<{ id: number }>(`${this.base}/users`, { username, password });
  /** An empty password keeps the old one. */
  editUser = (id: number, username: string, password: string) =>
    this.http.put<void>(`${this.base}/users/${id}`, { username, password });
  deleteUser = (id: number) => this.http.delete<void>(`${this.base}/users/${id}`);
  addHero = (userId: number, hero: NewHero) =>
    this.http.post<Hero>(`${this.base}/users/${userId}/characters`, hero);
  moveHero = (id: number, to: Position) =>
    this.http.put<void>(`${this.base}/characters/${id}/position`, to);
  skills = () => this.http.get<Skill[]>(`${this.base}/skills`);
  mobs = () => this.http.get<Mob[]>(`${this.base}/mobs`);
  world = (mapId: number) => this.http.get<{ heroes: Figure[]; mobs: MobFigure[] }>(`${this.base}/world?mapId=${mapId}`);
  walkmap = (mapId: number) => this.http.get(`${this.base}/maps/${mapId}/walkmap`, { responseType: 'arraybuffer' });
  bots = () => this.http.get<Hero[]>(`${this.base}/bots`);
  addBots = (count: number, mapId: number | null) =>
    this.http.post<{ count: number }>(`${this.base}/bots`, { count, mapId });
  deleteBots = (ids: number[]) => this.http.post<{ count: number }>(`${this.base}/bots/delete`, { ids });
  deleteAllBots = () => this.http.delete<{ count: number }>(`${this.base}/bots`);
  setStats = (id: number, stats: Stats & { level?: number }) => this.http.put<void>(`${this.base}/characters/${id}/stats`, stats);
  items = () => this.http.get<Item[]>(`${this.base}/items`);
  editItem = (id: number, edit: { name: string; description: string }) =>
    this.http.put<Item>(`${this.base}/items/${id}`, edit);
  /** The body is the picture file itself. */
  setImage = (id: number, file: File) =>
    this.http.put<Item>(`${this.base}/items/${id}/image`, file, { headers: { 'Content-Type': file.type || 'image/png' } });
  thumbUrl = (item: Item) => `${this.base}/items/${item.id}/thumb?v=${item.imageVersion}`;
  imageUrl = (item: Item) => `${this.base}/items/${item.id}/image?v=${item.imageVersion}`;
  carried = (heroId: number) => this.http.get<Carried[]>(`${this.base}/characters/${heroId}/items`);
  resetHero = (heroId: number) => this.http.post<void>(`${this.base}/characters/${heroId}/reset`, {});

  give = (heroId: number, itemId: number, rare = false) =>
    this.http.post<void>(`${this.base}/characters/${heroId}/items`, { itemId, rare });
  take = (heroId: number, instanceId: number) =>
    this.http.delete<void>(`${this.base}/characters/${heroId}/items/${instanceId}`);
  move = (heroId: number, instanceId: number, x: number, y: number) =>
    this.http.put<void>(`${this.base}/characters/${heroId}/items/${instanceId}/position`, { x, y });
  equip = (heroId: number, instanceId: number, equipped: boolean) =>
    this.http.put<void>(`${this.base}/characters/${heroId}/items/${instanceId}/equipped`, { equipped });
  deleteHero = (id: number) => this.http.delete<void>(`${this.base}/characters/${id}`);
}
