import { HttpErrorResponse } from '@angular/common/http';
import { Component, computed, inject, signal, ChangeDetectionStrategy } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Observable, firstValueFrom } from 'rxjs';
import { AdminApi, Hero, Meta, NewHero, User } from './admin-api';

@Component({
  selector: 'app-root',
  imports: [FormsModule],
  changeDetection: ChangeDetectionStrategy.Eager,
  templateUrl: './app.html',
})
export class App {
  private readonly api = inject(AdminApi);

  readonly tab = signal<'users' | 'bots'>('users');
  readonly bots = signal<Hero[]>([]);
  /** Ids of the ticked bots. */
  readonly ticked = signal<ReadonlySet<number>>(new Set());
  botCount = 10;
  botMap: number | null = null;

  readonly meta = signal<Meta>({ maps: [], heroClasses: [], maxHeroes: 5 });
  readonly users = signal<User[]>([]);
  readonly selectedId = signal<number | null>(null);
  readonly search = signal('');
  readonly message = signal<{ text: string; error: boolean } | null>(null);
  readonly busy = signal(false);
  /** The delete button that was pressed once and waits for the second press. */
  readonly confirming = signal('');

  readonly selected = computed(() => this.users().find((u) => u.id === this.selectedId()) ?? null);
  readonly shown = computed(() => {
    const text = this.search().trim().toLowerCase();
    return this.users().filter(
      (u) =>
        u.username.toLowerCase().includes(text) ||
        u.heroes.some((h) => h.name.toLowerCase().includes(text)),
    );
  });
  readonly freeSlots = computed(
    () => this.meta().maxHeroes - (this.selected()?.heroes.length ?? 0),
  );

  show(tab: 'users' | 'bots'): void {
    this.tab.set(tab);
    this.confirming.set('');
    this.message.set(null);
  }

  mapName(id: number): string {
    return this.meta().maps.find((m) => m.id === id)?.name ?? String(id);
  }

  tick(id: number, on: boolean): void {
    const next = new Set(this.ticked());
    if (on) next.add(id);
    else next.delete(id);
    this.ticked.set(next);
    this.confirming.set('');
  }

  tickAll(on: boolean): void {
    this.ticked.set(new Set(on ? this.bots().map((b) => b.id) : []));
    this.confirming.set('');
  }

  generateBots(): Promise<void> {
    return this.change(`${this.botCount} bots made`, this.api.addBots(this.botCount, this.botMap));
  }

  deleteTicked(): void {
    if (this.confirmed('ticked')) {
      const ids = [...this.ticked()];
      void this.change(`${ids.length} bots deleted`, this.api.deleteBots(ids));
    }
  }

  deleteAllBots(): void {
    if (this.confirmed('allbots')) {
      void this.change('All bots deleted', this.api.deleteAllBots());
    }
  }

  isOnline(user: User): boolean {
    return user.heroes.some((h) => h.online);
  }

  /** Who is online changes by itself; reload only while nobody is editing a row. */
  refresh(): Promise<void> {
    return this.run(() => this.load());
  }

  newUser = { username: '', password: '' };
  newHero: NewHero = this.emptyHero();

  constructor() {
    void this.run(async () => {
      this.meta.set(await firstValueFrom(this.api.meta()));
      await this.load();
    });
  }

  title(heroClass: string): string {
    return heroClass.charAt(0) + heroClass.slice(1).toLowerCase();
  }

  select(id: number): void {
    this.selectedId.set(id);
    this.confirming.set('');
    this.message.set(null);
    this.newHero = this.emptyHero();
  }

  addUser(): Promise<void> {
    const { username, password } = this.newUser;
    return this.change(`User ${username} added`, async () => {
      const { id } = await firstValueFrom(this.api.addUser(username, password));
      this.newUser = { username: '', password: '' };
      this.search.set('');
      this.selectedId.set(id);
    });
  }

  addHero(user: User): Promise<void> {
    return this.change(`Character ${this.newHero.name} added`, async () => {
      await firstValueFrom(this.api.addHero(user.id, this.newHero));
      this.newHero = this.emptyHero();
    });
  }

  saveHero(hero: Hero): Promise<void> {
    const { mapId, tileX, tileY, level } = hero;
    // No reload here: it would throw away unsaved edits in the other rows.
    return this.run(async () => {
      await firstValueFrom(this.api.moveHero(hero.id, { mapId, tileX, tileY, level }));
      this.message.set({ text: `${hero.name} saved`, error: false });
    });
  }

  deleteUser(user: User): void {
    if (this.confirmed('user' + user.id)) {
      void this.change(`User ${user.username} deleted`, this.api.deleteUser(user.id));
    }
  }

  deleteHero(hero: Hero): void {
    if (this.confirmed('hero' + hero.id)) {
      void this.change(`Character ${hero.name} deleted`, this.api.deleteHero(hero.id));
    }
  }

  private confirmed(key: string): boolean {
    const yes = this.confirming() === key;
    this.confirming.set(yes ? '' : key);
    return yes;
  }

  private change(done: string, work: Observable<unknown> | (() => Promise<void>)): Promise<void> {
    return this.run(async () => {
      await (typeof work === 'function' ? work() : firstValueFrom(work));
      await this.load();
      this.message.set({ text: done, error: false });
    });
  }

  private async load(): Promise<void> {
    this.users.set(await firstValueFrom(this.api.users()));
    this.bots.set(await firstValueFrom(this.api.bots()));
    const left = new Set(this.bots().map((b) => b.id));
    this.ticked.set(new Set([...this.ticked()].filter((id) => left.has(id))));
  }

  private async run(work: () => Promise<void>): Promise<void> {
    if (this.busy()) return;
    this.busy.set(true);
    this.message.set(null);
    try {
      await work();
    } catch (e) {
      const text =
        e instanceof HttpErrorResponse
          ? (e.error?.detail ?? 'The server does not answer. Is it running on port 8095?')
          : String(e);
      this.message.set({ text, error: true });
    } finally {
      this.busy.set(false);
    }
  }

  private emptyHero(): NewHero {
    return { name: '', heroClass: 'RIFLE', mapId: 1, tileX: 128, tileY: 128, level: 1 };
  }
}
