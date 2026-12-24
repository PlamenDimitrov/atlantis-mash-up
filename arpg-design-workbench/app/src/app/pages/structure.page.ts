import { Component, computed, signal } from '@angular/core';

interface TreeNode {
  name: string;
  file?: string;
  desc: string;
  children?: TreeNode[];
}

// The workbench as a component tree: what each part is, where it lives and what it does.
// Keep this in step with the code when a page, service or server file is added or removed.
const TREE: TreeNode[] = [
  {
    name: 'App shell',
    file: 'app/src/app/app.ts',
    desc: 'Root component. Top bar, left sidebar nav, toast, confirm sheet. Loads all data once at start.',
    children: [
      { name: 'Sidebar nav', desc: 'Left rail with the main links. Collapses to icons; state kept in localStorage.' },
      { name: 'Toast', file: 'app/src/app/services/ui.service.ts', desc: 'Short message shown at the bottom after a save or delete.' },
      { name: 'Confirm sheet', file: 'app/src/app/services/ui.service.ts', desc: 'Modal yes/no before a delete.' }
    ]
  },
  {
    name: 'Routes',
    file: 'app/src/app/app.routes.ts',
    desc: 'Hash routes (#/games, #/games/:id/<tab>). Every page is lazy-loaded.',
    children: [
      { name: 'games', desc: 'Games list page.' },
      { name: 'games/:id', desc: 'Game page: header, game switcher, section tabs.' }
    ]
  },
  {
    name: 'Pages',
    file: 'app/src/app/pages/',
    desc: 'One component per screen or tab. Each page reads and writes data through WorkbenchStore.',
    children: [
      {
        name: 'GamesPage',
        file: 'pages/games.page.ts',
        desc: 'Table of games with search, add, copy and delete. A row opens the game.'
      },
      {
        name: 'GameDetailPage',
        file: 'pages/game-detail.page.ts',
        desc: 'Shell for one game. Game switcher keeps the current tab and reloads the data for the new game.',
        children: [
          { name: 'GameOverviewTab', file: 'pages/game-overview.tab.ts', desc: 'Game command center: KPIs, roadmap progress, story, architecture, hosting and systems status cards.' },
          { name: 'GameRoadmapTab', file: 'pages/game-roadmap.tab.ts', desc: 'Vision and tickable milestone roadmap grouped by phase, with live progress bars.' },
          { name: 'GameTodosTab', file: 'pages/game-todos.tab.ts', desc: 'Open questions, unbuilt features and open bugs with priority, area filters and decision tracking.' },
          { name: 'GameHeroesTab', file: 'pages/game-heroes.tab.ts', desc: 'Heroes of the game: name, class, primary attribute, description. Add, edit, delete.' },
          { name: 'GameItemsTab', file: 'pages/game-items.tab.ts', desc: 'Items of the game: name, hero, damage range, options. Add, edit, delete.' },
          { name: 'GameSkillsTab', file: 'pages/game-skills.tab.ts', desc: 'Skills per hero. Add and edit in a popup form.' },
          { name: 'GameTypesTab', file: 'pages/game-types.tab.ts', desc: 'Damage, armor and magic type groups, one card per group.' },
          { name: 'GameStatProgressTab', file: 'pages/game-stat-progress.tab.ts', desc: 'Stat values per hero class per level. Add and edit in a popup form.' },
          { name: 'GameTalentTreeTab', file: 'pages/game-talent-tree.tab.ts', desc: 'Talent tree: nodes as boxes, links as lines, grouped by class. Pan, zoom, click a box for details.' },
          { name: 'GameDetailsTab', file: 'pages/game-details.tab.ts', desc: 'Game info: name, link, platforms, year, status, notes. Copy and delete the game.' }
        ]
      }
    ]
  },
  {
    name: 'Services',
    file: 'app/src/app/services/',
    desc: 'Data access and UI state, shared by all pages.',
    children: [
      {
        name: 'WorkbenchStore',
        file: 'app/src/app/services/workbench.store.ts',
        desc: 'Holds the games list in signals. Calls the /api routes for every create, read, update and delete.'
      },
      {
        name: 'UiService',
        file: 'app/src/app/services/ui.service.ts',
        desc: 'Owns the toast and the confirm sheet signals.'
      }
    ]
  },
  {
    name: 'Shared',
    file: 'app/src/app/shared/helpers.ts',
    desc: 'Small helpers: date format, status badge class, URL check.'
  },
  {
    name: 'Core (not used)',
    file: 'app/src/app/core/workbench-core.js',
    desc: 'Pure JavaScript from the earlier single-file app. No TypeScript file imports it, so it can be removed.'
  },
  {
    name: 'Static data (not used)',
    file: 'app/public/item-catalog.js',
    desc: 'Generated Path of Exile and Diablo II item list. Nothing reads it now; the items live in the database.'
  },
  {
    name: 'API and database',
    file: 'server/server.mjs',
    desc: 'Node server on port 4310. Serves the /api routes and the built app. Uses SQLite through node:sqlite.',
    children: [
      { name: 'Schema and seed', file: 'server/db.mjs', desc: 'Creates the tables (games, heroes, items, skills, types, stat_progress, talent_nodes, talent_connections) and the first games.' },
      { name: 'Import scripts', file: 'server/import-poe.mjs', desc: 'Load real data into the database: Path of Exile passive tree (import-poe.mjs), Dota 2 heroes and items (import-dota2.mjs).' },
      { name: 'Database', file: 'server/data/workbench.db', desc: 'The one SQLite file that holds all data.' }
    ]
  }
];

interface Row {
  id: string;
  depth: number;
  node: TreeNode;
  hasChildren: boolean;
}

function flatten(nodes: TreeNode[], depth = 0, parent = ''): { id: string; depth: number; node: TreeNode }[] {
  const out: { id: string; depth: number; node: TreeNode }[] = [];
  nodes.forEach((node, i) => {
    const id = parent ? `${parent}/${i}` : `${i}`;
    out.push({ id, depth, node });
    if (node.children) out.push(...flatten(node.children, depth + 1, id));
  });
  return out;
}

const ALL = flatten(TREE);
const WITH_CHILDREN = ALL.filter(r => r.node.children?.length).map(r => r.id);

function asText(nodes: TreeNode[], depth = 0): string {
  return nodes.map(n => {
    const line = `${'  '.repeat(depth)}- ${n.name}${n.file ? ` (${n.file})` : ''}: ${n.desc}`;
    return n.children ? `${line}\n${asText(n.children, depth + 1)}` : line;
  }).join('\n');
}

// Component tree of the workbench. Expand all, collapse all, or open single nodes. Copy as text for AI.
@Component({
  selector: 'app-structure',
  template: `
    <div class="page-head">
      <h1>Structure</h1>
      <p class="muted small">How the workbench is built: each part, its file and what it does.</p>
    </div>

    <div class="row" style="margin-bottom:12px; flex-wrap:wrap; gap:8px">
      <button class="btn" type="button" (click)="expandAll()">Expand all</button>
      <button class="btn ghost" type="button" (click)="collapseAll()">Collapse all</button>
      <button class="btn ghost" type="button" (click)="copyText()">{{ copied() ? 'Copied' : 'Copy as text' }}</button>
      <span class="tiny muted">{{ openCount() }} of {{ WITH_CHILDREN.length }} branches open</span>
    </div>

    <div class="card" style="padding:8px 0">
      <ul class="tree" role="tree" aria-label="Component tree">
        @for (row of visible(); track row.id) {
          <li role="treeitem" [attr.aria-level]="row.depth + 1" [attr.aria-expanded]="row.hasChildren ? isOpen(row.id) : null"
            [style.padding-left.px]="8 + row.depth * 18">
            @if (row.hasChildren) {
              <button type="button" class="tree-toggle" (click)="toggle(row.id)" [attr.aria-label]="(isOpen(row.id) ? 'Collapse ' : 'Expand ') + row.node.name">{{ isOpen(row.id) ? '▾' : '▸' }}</button>
            } @else {
              <span class="tree-toggle leaf" aria-hidden="true">•</span>
            }
            <div class="tree-body">
              <div>
                <b>{{ row.node.name }}</b>
                @if (row.node.file) { <code class="tree-file">{{ row.node.file }}</code> }
              </div>
              <div class="small muted">{{ row.node.desc }}</div>
            </div>
          </li>
        }
      </ul>
    </div>
  `,
  styles: `
    .tree { list-style: none; margin: 0; padding: 0; }
    .tree li { display: flex; gap: 6px; align-items: flex-start; padding-top: 7px; padding-bottom: 7px; border-top: 1px solid var(--border, rgba(127,127,127,.2)); }
    .tree li:first-child { border-top: 0; }
    .tree-toggle { width: 22px; height: 22px; flex: 0 0 22px; border: 0; background: none; color: inherit; cursor: pointer; font-size: 14px; line-height: 22px; padding: 0; }
    .tree-toggle.leaf { cursor: default; opacity: .5; text-align: center; }
    .tree-body { min-width: 0; }
    .tree-file { margin-left: 8px; font-size: 12px; opacity: .8; word-break: break-all; }
  `
})
export class StructurePage {
  readonly WITH_CHILDREN = WITH_CHILDREN;
  readonly open = signal<Set<string>>(new Set());
  readonly copied = signal(false);
  readonly openCount = computed(() => this.open().size);

  // A row is visible when every ancestor is open.
  readonly visible = computed<Row[]>(() => {
    const open = this.open();
    const out: Row[] = [];
    const hidden: number[] = [];
    for (const r of ALL) {
      while (hidden.length && hidden[hidden.length - 1] >= r.depth) hidden.pop();
      if (hidden.length) continue;
      const hasChildren = !!r.node.children?.length;
      out.push({ id: r.id, depth: r.depth, node: r.node, hasChildren });
      if (hasChildren && !open.has(r.id)) hidden.push(r.depth);
    }
    return out;
  });

  isOpen(id: string): boolean {
    return this.open().has(id);
  }

  toggle(id: string): void {
    this.open.update(s => {
      const next = new Set(s);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  }

  expandAll(): void {
    this.open.set(new Set(WITH_CHILDREN));
  }

  collapseAll(): void {
    this.open.set(new Set());
  }

  async copyText(): Promise<void> {
    try {
      await navigator.clipboard.writeText(asText(TREE));
      this.copied.set(true);
      setTimeout(() => this.copied.set(false), 1500);
    } catch {
      this.copied.set(false);
    }
  }
}
