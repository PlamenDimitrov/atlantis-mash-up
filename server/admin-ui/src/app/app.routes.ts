import { Routes } from '@angular/router';

/**
 * The address is the state of the page. The routes have no components: App reads the address and shows the
 * matching view, so every view and every id can be bookmarked and survives a reload.
 *
 *   /users                              the list of users
 *   /users/new                          the add-user pop-up
 *   /users/:userId                      a user with their heroes
 *   /users/:userId/new-hero             the add-hero pop-up
 *   /users/:userId/heroes/:heroId       the hero's edit pop-up
 *   /bots
 *   /mobs                               the monsters
 *   /skills                             hero skills and their ranks
 *   /map                                heroes and monsters on a map, teleport
 *   /about/:page                        the documentation: story and maps
 *   /items                              the catalogue
 *   /items/:itemId                      one item in the editor
 */
export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'users' },
  {
    path: 'users',
    children: [
      { path: 'new', children: [] },
      {
        path: ':userId',
        children: [{ path: 'new-hero', children: [] }, { path: 'heroes/:heroId', children: [] }],
      },
    ],
  },
  { path: 'bots', children: [] },
  { path: 'mobs', children: [] },
  { path: 'skills', children: [] },
  { path: 'network', children: [] },
  { path: 'about', children: [{ path: ':page', children: [] }] },
  { path: 'map', children: [] },
  { path: 'items', children: [{ path: ':itemId', children: [] }] },
  { path: '**', redirectTo: 'users' },
];
