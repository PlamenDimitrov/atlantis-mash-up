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
                <th>Skill</th><th>Class</th><th>Rank</th><th>Cooldown</th><th>Damage</th><th>Cast range</th><th>Radius</th><th>Learned by</th>
              </tr>
            </thead>
            <tbody>
              @for (s of skills(); track s.id) {
                @for (r of s.ranks; track r.rank) {
                  <tr>
                    <td><strong>{{ s.name }}</strong><br /><small>{{ s.id }} · {{ s.code }}</small></td>
                    <td>{{ s.heroClass.toLowerCase() }}</td>
                    <td>{{ r.rank }}</td>
                    <td>{{ r.cooldownMs / 1000 }} s</td>
                    <td>× {{ r.damageMultiplier }}</td>
                    <td>{{ r.castRangeCentitiles / 100 }} tiles</td>
                    <td>{{ r.effectRadiusCentitiles / 100 }} tiles</td>
                    <td>{{ r.heroes.join(', ') || '—' }}</td>
                  </tr>
                }
              } @empty {
                <tr><td colspan="8" class="hint">No skills.</td></tr>
              }
            </tbody>
          </table>
        </div>
        <p class="hint">These numbers are placeholders and the game does not use them yet: the grenade still does 5000 damage with no cooldown.</p>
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
