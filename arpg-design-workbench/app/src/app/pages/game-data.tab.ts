import { Component, computed, inject, input } from '@angular/core';
import { WorkbenchStore } from '../services/workbench.store';
import { GameCatalogTab } from './game-catalog.tab';

// Data sub-tab. Items have real data (the searchable catalog). Other categories have none yet.
@Component({
  selector: 'app-game-data',
  imports: [GameCatalogTab],
  template: `
    @if (topic() === 'items') {
      <app-game-catalog [id]="id()" />
    } @else {
      <div class="card">
        <h2>Real data</h2>
        <p class="muted small" style="margin:0">No real data for {{ label() }} yet. Sourced facts for this category are on the Facts tab.</p>
      </div>
    }
  `
})
export class GameDataTab {
  private readonly store = inject(WorkbenchStore);
  readonly id = input<string>('');
  readonly topic = input<string>('heroes');
  readonly label = computed(() => {
    const t = this.store.topics.find((x: any) => x.key === this.topic());
    return t ? t.label : this.topic();
  });
}
