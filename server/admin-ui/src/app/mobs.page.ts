import { Component, OnDestroy, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';
import { RefreshRate } from './refresh-rate';
import { AdminApi, GameMap, Mob } from './admin-api';

/** The monsters of the game: what they are, where they spawn and how strong they are. Alive counts refresh by themselves. */
@Component({
  selector: 'app-mobs',
  imports: [FormsModule],
  template: `
    <main class="wide">
      <section>
        <h2>Mobs <small>{{ shown().length }} of {{ mobs().length }}</small></h2>
        <div class="filters mobfilters">
          <input class="search" type="search" aria-label="Search mobs" placeholder="Search mobs or regions"
            [ngModel]="search()" (ngModelChange)="search.set($event)" />
          <label class="rate">Update
            <select aria-label="Update rate" [ngModel]="rate.ms()" (ngModelChange)="rate.set(+$event)">
              @for (o of rate.options; track o.ms) { <option [ngValue]="o.ms">{{ o.label }}</option> }
            </select>
          </label>
        </div>
        <div class="table-wrap">
          <table class="heroes mobs">
            <thead>
              <tr>
                <th></th><th>Name</th><th>Level</th><th>Spawns</th><th>HP</th><th>Armor</th><th>Damage</th><th>Gold</th><th>Exp</th><th>Alive</th><th>Respawn</th>
              </tr>
            </thead>
            <tbody>
              @for (m of shown(); track m.id) {
                <tr>
                  <td><img class="thumb" [src]="'mobs/' + m.code + '.png'" [alt]="m.name" width="48" height="48" loading="lazy" /></td>
                  <td><strong>{{ m.name }}</strong><br /><small>{{ m.code }}</small></td>
                  <td>{{ m.level }}</td>
                  <td>{{ m.region }}<br /><small>{{ mapName(m.mapId) }} · tile {{ m.spawnX }}, {{ m.spawnY }} · radius {{ m.spawnRadius }}</small></td>
                  <td>{{ m.maxHp }}</td>
                  <td>{{ m.armor }}</td>
                  <td>{{ m.dmgMin }}–{{ m.dmgMax }}<br /><small>{{ m.hitChance }}% hit · speed {{ m.attackSpeed }} · range {{ m.attackRange }}</small></td>
                  <td>0–{{ m.goldMax }}</td>
                  <td>{{ m.expReward }}</td>
                  <td><span [class.online]="m.alive > 0">{{ m.alive }}</span> / {{ m.spawnCount }}</td>
                  <td>{{ m.respawnSeconds }} s</td>
                </tr>
              } @empty {
                <tr><td colspan="11" class="hint">No mobs match.</td></tr>
              }
            </tbody>
          </table>
        </div>
        <p class="hint">Level, health, armor and damage are first guesses to balance later. Hero damage is 30–40 with armor 20, so a mob with armor 20 takes about 83% of a hit.</p>
      </section>
    </main>
  `,
})
export class MobsPage implements OnDestroy {
  private readonly api = inject(AdminApi);
  readonly rate = inject(RefreshRate);
  readonly maps = signal<GameMap[]>([]);
  readonly mobs = signal<Mob[]>([]);
  readonly search = signal('');
  readonly shown = computed(() => {
    const text = this.search().trim().toLowerCase();
    return this.mobs().filter((m) => m.name.toLowerCase().includes(text) || m.region.toLowerCase().includes(text));
  });
  private stop: () => void = () => {};

  constructor() {
    this.stop = this.rate.every(() => this.load());
    void firstValueFrom(this.api.meta()).then((m) => this.maps.set(m.maps));
  }

  mapName(id: number): string {
    return this.maps().find((m) => m.id === id)?.name ?? String(id);
  }

  private async load(): Promise<void> {
    this.mobs.set(await firstValueFrom(this.api.mobs()));
  }

  ngOnDestroy(): void {
    this.stop();
  }
}
