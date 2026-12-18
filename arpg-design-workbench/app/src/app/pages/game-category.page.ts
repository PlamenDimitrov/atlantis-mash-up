import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

// A category on a game page: sub-tabs for Data (real data) and Facts (sourced facts).
@Component({
  selector: 'app-game-category',
  imports: [RouterLink, RouterLinkActive, RouterOutlet],
  template: `
    <nav class="subtabs" aria-label="Category sections" style="margin-top:0">
      <a routerLink="data" routerLinkActive="active">Data</a>
      <a routerLink="facts" routerLinkActive="active">Facts</a>
    </nav>
    <router-outlet />
  `
})
export class GameCategoryPage {}
