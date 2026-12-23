import { HttpErrorResponse } from '@angular/common/http';
import { Component, computed, inject, signal, ChangeDetectionStrategy } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { NavigationEnd, Router } from '@angular/router';
import { Observable, firstValueFrom } from 'rxjs';
import { AboutPage } from './about.page';
import { MapPage } from './map.page';
import { MobsPage } from './mobs.page';
import { NetworkPage } from './network.page';
import { SkillsPage } from './skills.page';
import { AdminApi, Carried, Hero, Item, Meta, NewHero, Slot, User } from './admin-api';

@Component({
  selector: 'app-root',
  imports: [FormsModule, MobsPage, MapPage, SkillsPage, NetworkPage, AboutPage],
  changeDetection: ChangeDetectionStrategy.Eager,
  templateUrl: './app.html',
  host: { '(document:keydown.escape)': 'closeModal()' },
})
export class App {
  private readonly api = inject(AdminApi);
  private readonly router = inject(Router);

  readonly tab = signal<'users' | 'bots' | 'items' | 'mobs' | 'map' | 'skills' | 'network' | 'about'>('users');
  readonly slots: Slot[] = ['HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS', 'WEAPON', 'OFFHAND', 'POTION', 'UPGRADE'];
  readonly bots = signal<Hero[]>([]);
  /** Ids of the ticked bots. */
  readonly ticked = signal<ReadonlySet<number>>(new Set());
  botCount = 10;
  botMap: number | null = null;

  readonly meta = signal<Meta>({ maps: [], heroClasses: [], maxHeroes: 5, inventoryWidth: 16, inventoryHeight: 40 });
  readonly users = signal<User[]>([]);
  readonly selectedId = signal<number | null>(null);
  /** false: the user list; true: the page of the selected user with one box per character. */
  readonly userOpen = signal(false);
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

  show(tab: 'users' | 'bots' | 'items' | 'mobs' | 'map' | 'skills' | 'network' | 'about'): void {
    void this.router.navigate([tab]);
  }

  private applyTab(tab: 'users' | 'bots' | 'items' | 'mobs' | 'map' | 'skills' | 'network' | 'about'): void {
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

  private loaded = false;

  constructor() {
    this.router.events.subscribe((e) => {
      if (e instanceof NavigationEnd) this.apply();
    });
    void this.run(async () => {
      this.meta.set(await firstValueFrom(this.api.meta()));
      await this.load();
    }).then(() => {
      this.loaded = true; // after run(): the pop-up of an address loads its items with run() too
      this.apply();
    });
  }

  /** Shows what the address says. Called after every navigation, and once the data has arrived. */
  private apply(): void {
    const root = this.router.parseUrl(this.router.url).root.children['primary'];
    const part = root?.segments.map((x) => x.path) ?? [];
    const tab = part[0] === 'bots' || part[0] === 'items' || part[0] === 'mobs' || part[0] === 'map' || part[0] === 'skills' || part[0] === 'network' || part[0] === 'about' ? part[0] : 'users';
    const number = (text: string | undefined) => (text && /^\d+$/.test(text) ? Number(text) : null);
    if (this.tab() !== tab) this.applyTab(tab);
    if (tab === 'items') {
      const id = number(part[1]);
      if (this.editingId() !== id && (id == null || this.loaded)) this.applyItem(id);
      return;
    }
    if (tab !== 'users') return;
    const userId = number(part[1]);
    if (this.selectedId() !== userId) this.applySelect(userId);
    if (this.loaded && userId != null && !this.selected()) {
      void this.router.navigate(['users'], { replaceUrl: true }); // no such user
      return;
    }
    const modal = part[1] === 'new' ? 'user' : userId != null && part[2] === 'new-hero' ? 'hero' : '';
    const heroId = userId != null && part[2] === 'heroes' ? number(part[3]) : null;
    if (heroId != null) {
      if (!this.loaded) return; // the heroes are not here yet; this runs again when they are
      const hero = this.selected()?.heroes.find((h) => h.id === heroId);
      if (!hero) {
        void this.router.navigate(userId != null && this.selected() ? ['users', userId] : ['users'], { replaceUrl: true });
      } else if (this.modal() !== 'edit' || this.editHero()?.id !== heroId) {
        void this.applyEdit(hero);
      }
      return;
    }
    if (modal === 'user' && this.modal() !== 'user') this.applyAddUser();
    else if (modal === 'hero' && this.modal() !== 'hero') this.applyAddHero();
    else if (!modal && this.modal()) this.applyClose();
  }

  title(heroClass: string | null): string {
    return heroClass ? heroClass.charAt(0) + heroClass.slice(1).toLowerCase() : 'Every class';
  }

  /** The category of an item as shown: the upgrade stones are "Upgrades". */
  slotName(slot: Slot): string {
    return slot === 'UPGRADE' ? 'Upgrades' : this.title(slot);
  }

  /** Potions and stones: several lie in one stack. */
  stacks(slot: Slot): boolean {
    return slot === 'POTION' || slot === 'UPGRADE';
  }

  openUser(id: number): void {
    this.selectedId.set(id);
    this.userOpen.set(true);
    this.confirming.set('');
    this.message.set(null);
    this.newHero = this.emptyHero();
  }

  backToUsers(): void {
    this.userOpen.set(false);
    this.confirming.set('');
    this.message.set(null);
  }

  select(id: number | null): void {
    void this.router.navigate(id == null ? ['users'] : ['users', id]);
  }

  /** What is typed on the user's page; null: the name is untouched. An empty password keeps the old one. */
  readonly editName = signal<string | null>(null);
  readonly editPassword = signal('');

  userChanged(user: User): boolean {
    return (this.editName() ?? user.username) !== user.username || this.editPassword() !== '';
  }

  saveUser(user: User): Promise<void> {
    const name = (this.editName() ?? user.username).trim();
    const password = this.editPassword();
    return this.change(password ? `${name} saved with a new password` : `${name} saved`, async () => {
      await firstValueFrom(this.api.editUser(user.id, name, password));
      this.editName.set(null);
      this.editPassword.set('');
    });
  }

  private applySelect(id: number | null): void {
    this.editName.set(null);
    this.editPassword.set('');
    this.selectedId.set(id);
    this.openHeroId.set(null);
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
      void this.router.navigate(['users', id]);
    });
  }

  addHero(user: User): Promise<void> {
    return this.change(`Character ${this.newHero.name} added`, async () => {
      await firstValueFrom(this.api.addHero(user.id, this.newHero));
      this.newHero = this.emptyHero();
      this.closeModal();
    });
  }

  // ---- pop-ups: add user, add character, edit character

  readonly modal = signal<'' | 'user' | 'hero' | 'edit'>('');
  /** A copy of the character being edited: nothing changes until Save. */
  readonly editHero = signal<Hero | null>(null);

  openAddUser(): void {
    void this.router.navigate(['users', 'new']);
  }

  private applyAddUser(): void {
    this.newUser = { username: '', password: '' };
    this.modal.set('user');
  }

  openAddHero(): void {
    void this.router.navigate(['users', this.selectedId(), 'new-hero']);
  }

  private applyAddHero(): void {
    this.newHero = this.emptyHero();
    this.modal.set('hero');
  }

  openEdit(hero: Hero): void {
    void this.router.navigate(['users', this.selectedId(), 'heroes', hero.id]);
  }

  private async applyEdit(hero: Hero): Promise<void> {
    this.editHero.set({ ...hero });
    this.openHeroId.set(hero.id);
    this.carried.set([]);
    this.giveId = null;
    this.confirming.set('');
    this.modal.set('edit');
    await this.run(() => this.loadCarried(hero.id));
  }

  /** Closes the pop-up: back to the page under it. */
  closeModal(): void {
    if (!this.modal()) return;
    const user = this.selectedId();
    void this.router.navigate(user == null ? ['users'] : ['users', user]);
  }

  private applyClose(): void {
    this.modal.set('');
    this.editHero.set(null);
    this.openHeroId.set(null);
    this.confirming.set('');
  }

  /** As the server counts them: 5 a level, on top of the 170 a new hero starts with. */
  freePoints(h: Hero): number {
    return Math.max(0, 5 * (h.level - 1) + 170 - h.strength - h.agility - h.energy);
  }

  saveHero(): Promise<void> {
    const hero = this.editHero();
    if (!hero) return Promise.resolve();
    const { mapId, tileX, tileY, level, maxHp, hp, maxMana, mana, strength, agility, energy, doubleChance, trueStrikeChance, fatalChance } = hero;
    return this.run(async () => {
      await firstValueFrom(this.api.setStats(hero.id, { level, maxHp, hp, maxMana, mana, strength, agility, energy, doubleChance, trueStrikeChance, fatalChance }));
      await firstValueFrom(this.api.moveHero(hero.id, { mapId, tileX, tileY, level }));
      await this.load();
      this.message.set({ text: `${hero.name} saved`, error: false });
      this.closeModal();
    });
  }

  deleteUser(user: User): void {
    if (this.confirmed('user' + user.id)) {
      void this.change(`User ${user.username} deleted`, this.api.deleteUser(user.id));
    }
  }

  /** Back to a just registered hero: level 1, no items or gold, quests from the start, at the spawn. */
  resetHero(hero: Hero): void {
    if (this.confirmed('reset' + hero.id)) {
      void this.change(`Character ${hero.name} reset`, this.api.resetHero(hero.id)).then(() => this.loadCarried(hero.id));
    }
  }

  resetStones(hero: Hero): Promise<void> {
    return this.run(async () => {
      await firstValueFrom(this.api.resetStones(hero.id));
      hero.stonesToday = 0;
    });
  }

  deleteHero(hero: Hero): void {
    if (this.confirmed('hero' + hero.id)) {
      void this.change(`Character ${hero.name} deleted`, this.api.deleteHero(hero.id)).then(() => this.closeModal());
    }
  }

  // ---- inventory of the opened hero

  readonly openHeroId = signal<number | null>(null);
  readonly carried = signal<Carried[]>([]);
  giveId: number | null = null;
  giveCount = 1;

  /** The chosen item to give is one that stacks. */
  giveStacks(): boolean {
    const item = this.items().find((i) => i.id === this.giveId);
    return !!item && this.stacks(item.slot);
  }


  /** The item list of the opened hero, with what is worn first. */
  readonly inventory = computed(() => {
    const byId = new Map(this.items().map((i) => [i.id, i]));
    return this.carried()
      .map((c) => ({ ...c, item: byId.get(c.itemId) }))
      .filter((c): c is Carried & { item: Item } => !!c.item)
      .sort((a, b) => Number(b.equipped) - Number(a.equipped) || a.item.slot.localeCompare(b.item.slot));
  });

  readonly worn = computed(() => this.inventory().filter((e) => e.equipped));
  /** The paper doll: the places on the hero, in the order of its picture. Grade 0 (basic clothes) is never shown. */
  readonly doll: { slot: Slot; label: string }[] = [
    { slot: 'HELM', label: 'Helm' },
    { slot: 'WEAPON', label: 'Weapon 1' },
    { slot: 'ARMOR', label: 'Armor' },
    { slot: 'OFFHAND', label: 'Weapon 2' },
    { slot: 'GLOVES', label: 'Gloves' },
    { slot: 'PANTS', label: 'Pants' },
    { slot: 'BOOTS', label: 'Boots' },
  ];

  wornIn(slot: Slot) {
    return this.worn().find((e) => (e.secondHand ? 'OFFHAND' : e.item.slot) === slot) ?? null;
  }
  /** What lies in the grid. */
  readonly pack = computed(() => this.inventory().filter((e) => !e.equipped && e.x !== null));
  /** The item picked in the grid, to be moved to another cell. */
  readonly picked = signal<number | null>(null);
  readonly pickedEntry = computed(() => this.inventory().find((e) => e.id === this.picked()) ?? null);

  pick(id: number, event: Event): void {
    event.stopPropagation();
    this.picked.set(this.picked() === id ? null : id);
  }

  /** A tap on the grid: the picked item goes there, its top left cell on the tapped cell (kept inside the grid). */
  async moveTo(hero: Hero, event: MouseEvent): Promise<void> {
    const entry = this.pickedEntry();
    if (!entry || entry.equipped) return;
    const box = (event.currentTarget as HTMLElement).getBoundingClientRect();
    const { inventoryWidth: w, inventoryHeight: h } = this.meta();
    const x = Math.min(Math.max(0, Math.floor(((event.clientX - box.left) / box.width) * w)), w - entry.item.width);
    const y = Math.min(Math.max(0, Math.floor(((event.clientY - box.top) / box.height) * h)), h - entry.item.height);
    await this.run(async () => {
      await firstValueFrom(this.api.move(hero.id, entry.id, x, y));
      await this.loadCarried(hero.id);
    });
  }

  /** Items the opened hero's class can use. Grade 0 is left out: it is the basic clothes, never owned. */
  giveable(hero: Hero): Item[] {
    return this.items().filter((i) => (i.heroClass === hero.heroClass || i.heroClass === null) && i.grade > 0);
  }

  give(hero: Hero, rare = false): Promise<void> {
    const id = this.giveId;
    if (id == null) return Promise.resolve();
    return this.run(async () => {
      await firstValueFrom(this.api.give(hero.id, id, rare, this.giveStacks() ? this.giveCount : 1));
      this.giveId = null;
      await this.loadCarried(hero.id);
    });
  }

  take(hero: Hero, id: number): Promise<void> {
    return this.run(async () => {
      await firstValueFrom(this.api.take(hero.id, id));
      this.picked.set(null);
      await this.loadCarried(hero.id);
    });
  }

  equip(hero: Hero, id: number, on: boolean): Promise<void> {
    return this.run(async () => {
      await firstValueFrom(this.api.equip(hero.id, id, on));
      this.picked.set(null);
      await this.loadCarried(hero.id);
    });
  }

  private async loadCarried(heroId: number): Promise<void> {
    this.carried.set(await firstValueFrom(this.api.carried(heroId)));
  }

  // ---- the item catalogue

  readonly items = signal<Item[]>([]);
  readonly itemClass = signal('');
  readonly itemSlot = signal('');
  readonly itemGrade = signal('');
  readonly itemSearch = signal('');
  readonly editingId = signal<number | null>(null);
  draft = { name: '', description: '' };
  /** Shows the new picture at once, before the list has been reloaded. */
  readonly picturePreview = signal('');

  readonly shownItems = computed(() => {
    const text = this.itemSearch().trim().toLowerCase();
    return this.items().filter(
      (i) =>
        (!this.itemClass() || i.heroClass === this.itemClass()) &&
        (!this.itemSlot() || i.slot === this.itemSlot()) &&
        (!this.itemGrade() || String(i.grade) === this.itemGrade()) &&
        (!text || i.name.toLowerCase().includes(text) || i.code.includes(text)),
    );
  });
  readonly editing = computed(() => this.items().find((i) => i.id === this.editingId()) ?? null);

  thumb = (item: Item) => this.api.thumbUrl(item);
  image = (item: Item) => this.api.imageUrl(item);

  edit(item: Item | null): void {
    void this.router.navigate(item ? ['items', item.id] : ['items']);
  }

  private applyItem(id: number | null): void {
    const item = this.items().find((i) => i.id === id) ?? null;
    this.editingId.set(item?.id ?? null);
    this.draft = { name: item?.name ?? '', description: item?.description ?? '' };
    this.picturePreview.set('');
    this.confirming.set('');
    this.message.set(null);
  }

  saveItem(item: Item): Promise<void> {
    return this.run(async () => {
      await firstValueFrom(this.api.editItem(item.id, this.draft));
      await this.loadItems();
      this.message.set({ text: `${this.draft.name} saved`, error: false });
    });
  }

  uploadPicture(item: Item, input: HTMLInputElement): Promise<void> {
    const file = input.files?.[0];
    input.value = '';
    if (!file) return Promise.resolve();
    return this.run(async () => {
      await firstValueFrom(this.api.setImage(item.id, file));
      await this.loadItems();
      this.picturePreview.set('');
      this.message.set({ text: `New picture for ${item.name}`, error: false });
    });
  }

  private async loadItems(): Promise<void> {
    this.items.set(await firstValueFrom(this.api.items()));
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
    if (!this.users().some((u) => u.id === this.selectedId())) {
      this.selectedId.set(this.users()[0]?.id ?? null);
      this.userOpen.set(false);
    }
    await this.loadItems();
    const open = this.openHeroId();
    if (open != null) await this.loadCarried(open).catch(() => this.openHeroId.set(null));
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
    return { name: '', heroClass: 'RIFLE', ...this.startOf('RIFLE'), level: 1 };
  }

  /** Where a class starts: Rifle and Mage at the fountain of Water City, Warrior and Medic at the one of Land City. */
  startOf(heroClass: string): { mapId: number; tileX: number; tileY: number } {
    return heroClass === 'RIFLE' || heroClass === 'MAGE' ? { mapId: 2, tileX: 43, tileY: 46 } : { mapId: 1, tileX: 209, tileY: 54 };
  }
}
