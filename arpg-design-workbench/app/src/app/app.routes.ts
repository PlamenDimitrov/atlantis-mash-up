import { Routes } from '@angular/router';

// A game category (Heroes, Items, Upgrade System, Potions) has two sub-tabs: Data (real data) and Facts (sourced facts).
function category(key: string): Routes[number] {
  return {
    path: key,
    loadComponent: () => import('./pages/game-category.page').then(m => m.GameCategoryPage),
    children: [
      { path: '', redirectTo: 'data', pathMatch: 'full' },
      { path: 'data', data: { topic: key }, loadComponent: () => import('./pages/game-data.tab').then(m => m.GameDataTab) },
      { path: 'facts', data: { topic: key }, loadComponent: () => import('./pages/game-topic.tab').then(m => m.GameTopicTab) }
    ]
  };
}

export const routes: Routes = [
  { path: '', redirectTo: 'summary', pathMatch: 'full' },
  { path: 'summary', loadComponent: () => import('./pages/summary.page').then(m => m.SummaryPage) },
  { path: 'games', loadComponent: () => import('./pages/games.page').then(m => m.GamesPage) },
  {
    path: 'games/:id',
    loadComponent: () => import('./pages/game-detail.page').then(m => m.GameDetailPage),
    children: [
      { path: '', redirectTo: 'heroes', pathMatch: 'full' },
      category('heroes'),
      category('items'),
      category('upgrades'),
      category('potions'),
      { path: 'scores', loadComponent: () => import('./pages/game-scores.tab').then(m => m.GameScoresTab) },
      { path: 'details', loadComponent: () => import('./pages/game-details.tab').then(m => m.GameDetailsTab) }
    ]
  },
  { path: 'my-game', loadComponent: () => import('./pages/my-game.page').then(m => m.MyGamePage) },
  { path: 'rules', loadComponent: () => import('./pages/rules.page').then(m => m.RulesPage) },
  { path: 'prompt', loadComponent: () => import('./pages/prompt.page').then(m => m.PromptPage) },
  { path: 'data', loadComponent: () => import('./pages/data.page').then(m => m.DataPage) },
  { path: '**', redirectTo: 'summary' }
];
