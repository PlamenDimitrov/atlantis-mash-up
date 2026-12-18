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

export interface Hero extends NewHero {
  id: number;
  slot: number;
  /** null when not in the world, else the transport in use. */
  online: string | null;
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
  deleteUser = (id: number) => this.http.delete<void>(`${this.base}/users/${id}`);
  addHero = (userId: number, hero: NewHero) =>
    this.http.post<Hero>(`${this.base}/users/${userId}/characters`, hero);
  moveHero = (id: number, to: Position) =>
    this.http.put<void>(`${this.base}/characters/${id}/position`, to);
  bots = () => this.http.get<Hero[]>(`${this.base}/bots`);
  addBots = (count: number, mapId: number | null) =>
    this.http.post<{ count: number }>(`${this.base}/bots`, { count, mapId });
  deleteBots = (ids: number[]) => this.http.post<{ count: number }>(`${this.base}/bots/delete`, { ids });
  deleteAllBots = () => this.http.delete<{ count: number }>(`${this.base}/bots`);
  deleteHero = (id: number) => this.http.delete<void>(`${this.base}/characters/${id}`);
}
