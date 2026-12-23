import { Component, ElementRef, OnDestroy, computed, effect, inject, signal, viewChild } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';
import { RefreshRate } from './refresh-rate';
import { AdminApi, Figure, GameMap, Mob, MobFigure, MobSpot } from './admin-api';

const COLORS: Record<string, string> = { RIFLE: '#ffb74d', MAGE: '#ba68c8', WARRIOR: '#ef5350', MEDIC: '#66bb6a' };

/**
 * Every hero and monster on a map, live. Drag a player's hero (online or offline) on the map, or drag its name from the
 * list onto the map; or pick it and click the target tile.
 * The ground is drawn from the server's walk map (65536 tile bytes: 1 safe, 2 wall, 4 blocked, 8 low ground, 16 shallow lake).
 */
@Component({
  selector: 'app-map',
  imports: [FormsModule],
  template: `
    <main class="wide">
      <section>
        <div class="title">
          <h2>Map <small>{{ onMap().length }} heroes · {{ mobsOnMap().filter(m => m.alive).length }} mobs</small></h2>
        </div>
        <div class="cities" role="group" aria-label="Map">
          @for (m of maps(); track m.id) {
            <button type="button" [attr.aria-pressed]="m.id === mapId()" [class.active]="m.id === mapId()" (click)="mapId.set(m.id)">
              <i [class.land]="m.land"></i> {{ m.name }} <small>{{ m.firstLevel }}–{{ m.firstLevel + 100 }}{{ m.land ? '' : ' · no land yet' }}</small>
            </button>
          }
        </div>
        <div class="filters mapbar">
          <label class="rate">Update
            <select aria-label="Update rate" [ngModel]="rate.ms()" (ngModelChange)="rate.set(+$event)">
              @for (o of rate.options; track o.ms) { <option [ngValue]="o.ms">{{ o.label }}</option> }
            </select>
          </label>
          <label class="check"><input type="checkbox" [ngModel]="showBots()" (ngModelChange)="showBots.set($event)" /> bots</label>
          <label class="check"><input type="checkbox" [ngModel]="showMobs()" (ngModelChange)="showMobs.set($event)" /> mobs</label>
        </div>
        <p class="hint">{{ status() }}</p>
        <div class="mapwrap">
          <canvas #canvas width="768" height="768" style="touch-action: none" (pointerdown)="down($event)" (pointermove)="move($event)"
            (pointerup)="up($event)" (pointercancel)="drag.set(null)" (mouseleave)="cursor.set('')" (dragover)="$event.preventDefault()"
            (drop)="drop($event)" [style.cursor]="drag() ? 'grabbing' : heroId() === null ? 'default' : 'crosshair'"></canvas>
        </div>
        <p class="hint">{{ cursor() }}</p>
        <div class="filters" role="group" aria-label="Heroes">
          @for (h of players(); track h.id) {
            <button type="button" draggable="true" [attr.aria-pressed]="h.id === heroId()"
              [style.border]="'2px solid ' + (h.id === heroId() ? '#ffeb3b' : color(h))" [style.opacity]="h.kind === 'ONLINE' ? 1 : 0.7"
              style="cursor: grab" (click)="heroId.set(h.id === heroId() ? null : h.id)" (dragstart)="chipDrag($event, h)">
              {{ h.kind === 'ONLINE' ? '●' : '○' }} {{ h.name }} · {{ mapName(h.mapId) }} {{ h.x }},{{ h.y }}
            </button>
          }
        </div>
        <div class="legend">
          <span><i class="sq" style="background:#3a5c4a"></i> path</span>
          <span><i class="sq" style="background:#968c5a"></i> safe zone</span>
          <span><i class="sq" style="background:#1c2226"></i> blocked</span>
          <span><i class="sq" style="background:#285a96"></i> river or lava</span>
          <span><i style="background:#fff;outline:2px solid #1a7f37"></i> online hero (selected: yellow ring)</span>
          <span><i style="background:#8aa"></i> bot</span>
          <span><i style="background:#c9a96a"></i> offline hero</span>
          <span><img src="map/mob.png" alt="" width="22" height="22" /> mob spot</span>
          <span><img src="map/elite.png" alt="" width="22" height="22" /> elite</span>
          <span><img src="map/boss.png" alt="" width="26" height="26" /> boss</span>
        </div>
      </section>
    </main>
  `,
  styles: `
    .cities { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 8px; margin: 12px 0; }
    .cities button { display: flex; align-items: center; gap: 8px; text-align: left; }
    .cities button.active { border-color: var(--accent); color: var(--accent); }
    .cities small { margin-left: auto; white-space: nowrap; }
    .cities i { flex: none; width: 14px; height: 14px; border: 1px solid var(--line); border-radius: 3px; background: #000; }
    .cities i.land { background: rgb(58 92 74); }
    .mapbar { grid-template-columns: 1fr auto auto; }
  `,
})
export class MapPage implements OnDestroy {
  private readonly api = inject(AdminApi);
  readonly rate = inject(RefreshRate);
  private readonly canvas = viewChild.required<ElementRef<HTMLCanvasElement>>('canvas');
  private static readonly SCALE = 3;   // pixels per tile

  readonly maps = signal<GameMap[]>([]);
  readonly mapId = signal(1);
  readonly heroId = signal<number | null>(null);
  readonly showBots = signal(true);
  readonly showMobs = signal(true);
  readonly heroes = signal<Figure[]>([]);
  readonly mobs = signal<MobFigure[]>([]);
  readonly spots = signal<MobSpot[]>([]);
  readonly mobTypes = signal<Mob[]>([]);
  readonly status = signal('Drag a hero onto the map, or pick one and click the target tile.');
  readonly cursor = signal('');
  private readonly ground = signal<Uint8Array | null>(null);
  private readonly hasLand = computed(() => this.maps().find((m) => m.id === this.mapId())?.land ?? true);
  private groundOf = 0;
  private picture: ImageData | null = null;
  /** The marks of a spot of mobs, an elite and a boss (game/ui/map-marks); the game's map has the same. */
  private readonly marks = ['mob', 'elite', 'boss'].map((name) => {
    const image = new Image();
    image.onload = () => this.draw();
    image.src = `map/${name}.png`;
    return image;
  });
  private pictureOf: Uint8Array | null | undefined = undefined;

  /** The heroes that can be moved: players' own, online first. Bots walk on their own. */
  readonly players = computed(() =>
    this.heroes().filter((h) => h.kind !== 'BOT').sort((a, b) => b.kind.localeCompare(a.kind) || a.name.localeCompare(b.name)));
  /** A hero being dragged on the map: where the pointer started and is now (canvas pixels). */
  readonly drag = signal<{ id: number; from: [number, number]; to: [number, number] } | null>(null);
  readonly onMap = computed(() => this.heroes().filter((h) => h.mapId === this.mapId()));
  readonly mobsOnMap = computed(() => this.mobs().filter((m) => m.mapId === this.mapId()));
  private stop: () => void = () => {};

  constructor() {
    void firstValueFrom(this.api.meta()).then((m) => this.maps.set(m.maps));
    void firstValueFrom(this.api.mobs()).then((m) => this.mobTypes.set(m));
    this.stop = this.rate.every(() => this.load());
    effect(() => {
      const id = this.mapId();
      void this.loadGround(id);
    });
    effect(() => {
      this.heroes();
      this.mobs();
      this.mobTypes();
      this.ground();
      this.showBots();
      this.showMobs();
      this.heroId();
      this.drag();
      this.hasLand();
      this.draw();
    });
  }

  mapName(id: number): string {
    return this.maps().find((m) => m.id === id)?.name ?? String(id);
  }

  private async load(): Promise<void> {
    const w = await firstValueFrom(this.api.world(this.mapId()));
    this.heroes.set(w.heroes);
    this.mobs.set(w.mobs);
    this.spots.set(w.spots);
    const sel = this.heroId();
    if (sel !== null && !w.heroes.some((h) => h.id === sel && h.kind !== 'BOT')) this.heroId.set(null);
  }

  private async loadGround(id: number): Promise<void> {
    this.picture = null;
    this.ground.set(null);
    this.groundOf = id;
    try {
      const bytes = new Uint8Array(await firstValueFrom(this.api.walkmap(id)));
      if (this.groundOf === id) this.ground.set(bytes);
    } catch {
      if (this.groundOf === id) this.ground.set(null);   // no land made yet: drawn black
    }
  }

  color(h: Figure): string {
    return COLORS[h.heroClass] ?? '#1a7f37';
  }

  /** Canvas pixels of a mouse or drag event. */
  private pixelAt(e: MouseEvent): [number, number] {
    const c = this.canvas().nativeElement;
    const r = c.getBoundingClientRect();
    return [((e.clientX - r.left) / r.width) * c.width, ((e.clientY - r.top) / r.height) * c.height];
  }

  /** Tile under canvas pixels (the game's tile numbers): x runs to the left and y up, as Unreal's top view shows the world. */
  private tileAt([px, py]: [number, number]): { x: number; y: number } {
    const clamp = (v: number) => Math.min(255, Math.max(0, v));
    return { x: clamp(255 - Math.floor(px / MapPage.SCALE)), y: clamp(255 - Math.floor(py / MapPage.SCALE)) };
  }

  private bitsAt(t: { x: number; y: number }): number {
    const g = this.ground();
    return g ? g[t.y * 256 + t.x] : 0;
  }

  down(e: PointerEvent): void {
    if (e.button !== 0) return;
    const at = this.pixelAt(e);
    const S = MapPage.SCALE;
    let best: Figure | null = null;
    let near = 12;                       // canvas pixels around a dot that still grab it
    for (const h of this.players()) {
      if (h.mapId !== this.mapId()) continue;
      const d = Math.hypot((255 - h.x) * S + S / 2 - at[0], (255 - h.y) * S + S / 2 - at[1]);
      if (d < near) { near = d; best = h; }
    }
    if (best) {
      this.heroId.set(best.id);
      this.drag.set({ id: best.id, from: at, to: at });
      this.canvas().nativeElement.setPointerCapture(e.pointerId);
    }
  }

  move(e: PointerEvent): void {
    const at = this.pixelAt(e);
    const d = this.drag();
    if (d) this.drag.set({ ...d, to: at });
    const t = this.tileAt(at);
    const bits = this.bitsAt(t);
    const what = [bits & 1 ? 'safe zone' : '', bits & 4 ? 'blocked' : '', bits & 8 ? 'low ground' : ''].filter(Boolean).join(', ');
    this.cursor.set(!this.hasLand() ? 'no land yet' : `tile ${t.x}, ${t.y}${what ? ' · ' + what : ''}`);
  }

  up(e: PointerEvent): void {
    if (e.button !== 0) return;
    const at = this.pixelAt(e);
    const d = this.drag();
    this.drag.set(null);
    if (d) {
      if (Math.hypot(at[0] - d.from[0], at[1] - d.from[1]) > 6) void this.send(d.id, this.tileAt(at));   // else it was only a pick
      return;
    }
    const id = this.heroId();
    if (id === null) this.status.set('Pick a hero first, or drag one onto the map.');
    else void this.send(id, this.tileAt(at));
  }

  chipDrag(e: DragEvent, h: Figure): void {
    this.heroId.set(h.id);
    e.dataTransfer?.setData('text/plain', String(h.id));
  }

  drop(e: DragEvent): void {
    e.preventDefault();
    const id = Number(e.dataTransfer?.getData('text/plain'));
    if (this.players().some((h) => h.id === id)) void this.send(id, this.tileAt(this.pixelAt(e)));
  }

  private async send(id: number, t: { x: number; y: number }): Promise<void> {
    const hero = this.heroes().find((h) => h.id === id);
    const name = hero?.name ?? 'Hero';
    if (!this.hasLand()) {
      this.status.set(`${name} was not moved: ${this.mapName(this.mapId())} has no land yet.`);
      return;
    }
    if (this.bitsAt(t) & 4) {
      this.status.set(`${name} was not moved: ${t.x}, ${t.y} is blocked.`);
      return;
    }
    try {
      await firstValueFrom(this.api.moveHero(id, { mapId: this.mapId(), tileX: t.x, tileY: t.y }));
      this.status.set(`${name} was moved to ${this.mapName(this.mapId())} ${t.x}, ${t.y}${hero?.kind === 'ONLINE' ? '' : ' (offline: starts there next time)'}.`);
      await this.load();
    } catch {
      this.status.set('The move failed.');
    }
  }

  private draw(): void {
    const c = this.canvas().nativeElement;
    const ctx = c.getContext('2d');
    if (!ctx) return;
    const S = MapPage.SCALE;
    const g = this.ground();
    if (!this.picture || this.pictureOf !== g) {
      this.pictureOf = g;
      const img = ctx.createImageData(256 * S, 256 * S);
      for (let y = 0; y < 256; y++) {
        for (let x = 0; x < 256; x++) {
          const b = g ? g[y * 256 + x] : 0;
          let col = g ? [58, 92, 74] : [0, 0, 0];        // walkable; black: no land yet
          if (b & 8) col = [40, 90, 150];                // low ground: river, lava
          if (b & 16) col = [52, 120, 130];             // the shallow lake
          if (b & 1) col = [150, 140, 90];               // safe zone
          if (b & 4 && !(b & 8)) col = [28, 34, 38];     // blocked
          else if (b & 2) col = [90, 70, 60];            // wall
          for (let j = 0; j < S; j++) {
            for (let i = 0; i < S; i++) {
              const o = (((255 - y) * S + j) * 256 * S + (255 - x) * S + i) * 4;
              img.data[o] = col[0]; img.data[o + 1] = col[1]; img.data[o + 2] = col[2]; img.data[o + 3] = 255;
            }
          }
        }
      }
      this.picture = img;
    }
    ctx.putImageData(this.picture, 0, 0);
    const at = (x: number, y: number) => [(255 - x) * S + S / 2, (255 - y) * S + S / 2];
    const map = this.mapId();
    if (this.showMobs()) {
      for (const p of this.spots()) {
        if (p.mapId !== map || p.tier !== 0) continue;
        const [px, py] = at(p.x, p.y);
        ctx.drawImage(this.marks[0], px - 15, py - 15, 30, 30);
      }
      const tiers = new Map(this.mobTypes().map((t) => [t.id, t.tier]));
      for (const m of this.mobs()) {
        if (m.mapId !== map || !m.alive) continue;
        const [px, py] = at(m.x, m.y);
        const tier = tiers.get(m.typeId) ?? 0;
        if (tier === 0) continue;                  // the spot's own mark stands for them
        const half = tier === 1 ? 15 : 18;
        ctx.drawImage(this.marks[tier], px - half, py - half, half * 2, half * 2);
      }
    }
    for (const h of this.heroes()) {
      if (h.mapId !== map) continue;
      if (h.kind === 'BOT' && !this.showBots()) continue;
      const [px, py] = at(h.x, h.y);
      ctx.beginPath();
      ctx.arc(px, py, h.kind === 'BOT' ? 3 : h.kind === 'ONLINE' ? 5 : 4, 0, Math.PI * 2);
      ctx.fillStyle = h.kind === 'ONLINE' ? '#ffffff' : h.kind === 'BOT' ? '#88aaaa' : '#c9a96a';
      ctx.fill();
      if (h.kind !== 'BOT') {
        ctx.lineWidth = 2;
        ctx.strokeStyle = h.id === this.heroId() ? '#ffeb3b' : COLORS[h.heroClass] ?? '#1a7f37';
        ctx.stroke();
        ctx.font = '12px system-ui';
        ctx.fillStyle = '#fff';
        ctx.strokeStyle = '#000';
        ctx.lineWidth = 3;
        ctx.strokeText(h.name, px + 8, py + 4);
        ctx.fillText(h.name, px + 8, py + 4);
      }
    }
    if (!this.hasLand()) {
      ctx.textAlign = 'center';
      ctx.font = '600 28px system-ui';
      ctx.fillStyle = '#9aa';
      ctx.fillText(`${this.mapName(map)}: no land yet`, c.width / 2, c.height / 2);
      ctx.textAlign = 'start';
    }
    const d = this.drag();
    if (d) {                              // the hero in the hand
      ctx.beginPath();
      ctx.arc(d.to[0], d.to[1], 7, 0, Math.PI * 2);
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#ffeb3b';
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(d.from[0], d.from[1]);
      ctx.lineTo(d.to[0], d.to[1]);
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  }

  ngOnDestroy(): void {
    this.stop();
  }
}
