import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: 'games', pathMatch: 'full' },
  { path: 'games', loadComponent: () => import('./pages/games.page').then(m => m.GamesPage) },
  { path: 'structure', loadComponent: () => import('./pages/structure.page').then(m => m.StructurePage) },
  {
    path: 'games/:id',
    loadComponent: () => import('./pages/game-detail.page').then(m => m.GameDetailPage),
    children: [
      { path: '', redirectTo: 'overview', pathMatch: 'full' },
      { path: 'overview', loadComponent: () => import('./pages/game-overview.tab').then(m => m.GameOverviewTab) },
      { path: 'roadmap', loadComponent: () => import('./pages/game-roadmap.tab').then(m => m.GameRoadmapTab) },
      { path: 'todos', loadComponent: () => import('./pages/game-todos.tab').then(m => m.GameTodosTab) },
      { path: 'heroes', loadComponent: () => import('./pages/game-heroes.tab').then(m => m.GameHeroesTab) },
      { path: 'items', loadComponent: () => import('./pages/game-items.tab').then(m => m.GameItemsTab) },
      { path: 'skills', loadComponent: () => import('./pages/game-skills.tab').then(m => m.GameSkillsTab) },
      { path: 'types', loadComponent: () => import('./pages/game-types.tab').then(m => m.GameTypesTab) },
      { path: 'pvp-modes', loadComponent: () => import('./pages/game-pvp-modes.tab').then(m => m.GamePvpModesTab) },
      { path: 'stat-progress', loadComponent: () => import('./pages/game-stat-progress.tab').then(m => m.GameStatProgressTab) },
      { path: 'talent-tree', loadComponent: () => import('./pages/game-talent-tree.tab').then(m => m.GameTalentTreeTab) },
      { path: 'quests', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'pots', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'currency-system', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'economy', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'guild', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'events', loadComponent: () => import('./pages/game-events.tab').then(m => m.GameEventsTab) },
      { path: 'leaderboard', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'daily-weekly-targets', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'daily-engagement', loadComponent: () => import('./pages/game-research.tab').then(m => m.GameResearchTab) },
      { path: 'details', loadComponent: () => import('./pages/game-details.tab').then(m => m.GameDetailsTab) }
    ]
  },
  { path: '**', redirectTo: 'games' }
];
