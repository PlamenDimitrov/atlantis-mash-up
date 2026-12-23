import { Component, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { AdminApi, Skill } from './admin-api';

/** The hero skills and the numbers of their ranks, as the database holds them. Read only. */
@Component({
  selector: 'app-skills',
  template: `
    <main class="wide">
      <section>
        <h2>Skills <small>{{ skills().length }}</small></h2>
        <div class="table-wrap">
          <table class="heroes">
            <thead>
              <tr>
                <th>Skill</th><th>Class</th><th>Type</th><th>Rank</th><th>Cooldown</th><th>Damage</th><th>Cast range</th><th>Radius</th><th>Bounces</th><th>Learned by</th>
              </tr>
            </thead>
            <tbody>
              @for (s of skills(); track s.id) {
                @for (r of s.ranks; track r.rank) {
                  <tr>
                    <td><strong>{{ s.name }}</strong><br /><small>{{ s.id }} · {{ s.code }}</small></td>
                    <td>{{ s.heroClass.toLowerCase() }}</td>
                    <td>{{ s.kind.toLowerCase() }}</td>
                    <td>{{ r.rank }}</td>
                    <td>{{ r.cooldownMs ? r.cooldownMs / 1000 + ' s' : '—' }}</td>
                    <td>× {{ r.damageMultiplier }}</td>
                    <td>{{ r.castRangeCentitiles ? r.castRangeCentitiles / 100 + ' tiles' : '—' }}</td>
                    <td>{{ r.effectRadiusCentitiles / 100 }} tiles</td>
                    <td>{{ r.bounces ? r.bounces + ' at ' + r.bouncePercent + ' %' : '—' }}</td>
                    <td>{{ r.heroes.join(', ') || '—' }}</td>
                  </tr>
                }
              } @empty {
                <tr><td colspan="10" class="hint">No skills.</td></tr>
              }
            </tbody>
          </table>
        </div>
        <p class="hint">First guesses. Active skills are pressed; passive ones work by themselves: Weapon Bounce goes off on every normal hit that lands. The grenade does a flat 5000 damage whatever its multiplier says.</p>
      </section>
    </main>
  `,
})
export class SkillsPage {
  private readonly api = inject(AdminApi);
  readonly skills = signal<Skill[]>([]);

  constructor() {
    void firstValueFrom(this.api.skills()).then((s) => this.skills.set(s));
  }
}
