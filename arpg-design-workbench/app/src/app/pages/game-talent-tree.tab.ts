import { Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { TalentConnection, TalentConnectionInput, TalentNode, TalentNodeInput, WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

interface TalentNodeDraft extends TalentNodeInput {
  heroClass: string;
  statModifiersStr: string;
}

// Box size in tree units, by node type. Sample trees and the full passive tree share this.
const BOX_SIZE: Record<string, number> = { normal: 14, notable: 22, keystone: 30, starting: 22, ascendancy: 16, jewel: 18 };
const VIEW_W = 1000;
const VIEW_H = 560;
const POE_NAME = 'Path of Exile';
const POE_CLASSES = ['Marauder', 'Ranger', 'Witch', 'Duelist', 'Templar', 'Shadow', 'Scion'];

// Talent tree: each node is a box, each link is a line between two boxes. Nodes are grouped by class.
@Component({
  selector: 'app-game-talent-tree',
  imports: [FormsModule],
  template: `
    <div class="row between" style="margin-bottom:10px">
      <div class="row">
        <h2 style="margin:0">Talent Tree</h2>
        <span class="tiny muted">{{ classNodes().length }} nodes · {{ classConnections().length }} links</span>
      </div>
      <div class="row">
        <button class="btn ghost" id="addTalentLink" (click)="openConnDialog()" [disabled]="classNodes().length < 2">+ Link</button>
        <button class="btn" id="addTalentNode" (click)="openNewNode()">+ Node</button>
      </div>
    </div>

    <div class="card" style="margin-bottom:10px">
      <div class="row" style="gap:8px;flex-wrap:wrap">
        @for (cls of classes(); track cls) {
          <button class="btn small" [class.ghost]="selectedClass() !== cls" (click)="selectClass(cls)">{{ cls }}</button>
        } @empty {
          <span class="muted small">No classes yet. Add a node, or add the sample tree below.</span>
        }
      </div>
      @if (isPoe()) {
        <div class="row" style="gap:8px;margin-top:10px;align-items:flex-end">
          <label class="field" style="margin:0"><span class="lbl">Path of Exile class</span>
            <select [(ngModel)]="sampleClass" name="sampleClass">
              @for (c of poeClasses; track c) { <option [value]="c">{{ c }}</option> }
            </select></label>
          <button class="btn" id="addSampleTree" (click)="addSample()">Add sample tree</button>
          <span class="tiny muted">Sample layout for testing, not the real passive tree. Replaces that class's nodes and links.</span>
        </div>
      }
    </div>

    <div class="card" style="padding:8px">
      <div class="row" style="gap:6px;margin-bottom:6px">
        <button class="btn small ghost" (click)="zoomBy(1.25)" aria-label="Zoom in">+</button>
        <button class="btn small ghost" (click)="zoomBy(0.8)" aria-label="Zoom out">−</button>
        <button class="btn small ghost" (click)="fit()">Fit</button>
        <span class="tiny muted">Drag to pan · wheel to zoom · click a box for details</span>
      </div>
      <svg class="tree" [attr.viewBox]="viewBox()" preserveAspectRatio="xMidYMid meet"
           (pointerdown)="onDown($event)" (pointermove)="onMove($event)" (pointerup)="onUp()" (pointerleave)="onUp()"
           (wheel)="onWheel($event)" (click)="selectedNode.set(null)">
        @for (l of links(); track l.id) {
          <line class="link" [attr.x1]="l.x1" [attr.y1]="l.y1" [attr.x2]="l.x2" [attr.y2]="l.y2"></line>
        }
        @for (n of classNodes(); track n.id) {
          <g class="node" [attr.data-type]="n.type" [class.selected]="selectedNode()?.id === n.id"
             [attr.transform]="'translate(' + (n.x - size(n) / 2) + ',' + (n.y - size(n) / 2) + ')'"
             (click)="onNodeClick($event, n)">
            <title>{{ n.name }}: {{ n.description }}</title>
            <rect [attr.width]="size(n)" [attr.height]="size(n)" rx="3"></rect>
            @if (labels()) {
              <text class="name" [attr.x]="size(n) + 4" [attr.y]="size(n) / 2 + 4">{{ short(n.name) }}</text>
            }
          </g>
        } @empty {
          <text class="empty" [attr.x]="viewW / 2" [attr.y]="viewH / 2" text-anchor="middle">No nodes for this class yet.</text>
        }
      </svg>
    </div>

    @if (selectedNode(); as n) {
      <div class="card" style="margin-top:10px">
        <div class="row between">
          <div>
            <h3 style="margin:0">{{ n.name }}</h3>
            <span class="tiny muted">{{ n.nodeId }} · {{ n.type }}{{ n.isStarting ? ' · starting' : '' }} · {{ n.heroClass }}</span>
          </div>
          <div class="row">
            <button class="btn small ghost" (click)="editNode(n)">Edit</button>
            <button class="btn small danger" (click)="deleteNode(n)">Delete</button>
          </div>
        </div>
        <p class="small" style="margin:8px 0; white-space:pre-line">{{ n.description || 'No description.' }}</p>
        @if (n.statModifiers.length) {
          <ul class="small" style="margin:0 0 8px 18px">
            @for (m of n.statModifiers; track $index) {
              <li>{{ m.stat }}: {{ m.value > 0 ? '+' : '' }}{{ m.value }}{{ m.pct ? '%' : '' }}</li>
            }
          </ul>
        }
        <h3 style="margin-top:10px">Links</h3>
        @for (c of linksOf(n); track c.id) {
          <div class="item">
            <span class="small">{{ c.fromNode }} → {{ c.toNode }}</span>
            <button class="btn small danger" (click)="deleteLink(c)">Remove</button>
          </div>
        } @empty {
          <p class="muted small">No links.</p>
        }
      </div>
    }

    @if (nodeDialogOpen()) {
      <div class="sheet-backdrop" (click)="closeNodeDialog()">
        <form class="sheet form" role="dialog" aria-modal="true" [attr.aria-label]="editingNode() ? 'Edit node' : 'New node'"
          (click)="$event.stopPropagation()" (ngSubmit)="saveNode()">
          <h2>{{ editingNode() ? 'Edit node' : 'New node' }}</h2>
          <label class="field"><span class="lbl">Class</span>
            <input type="text" list="talentClasses" [(ngModel)]="nodeDraft.heroClass" name="nodeClass" placeholder="e.g. Marauder" required>
            <datalist id="talentClasses">
              @for (c of classes(); track c) { <option [value]="c"></option> }
            </datalist></label>
          <label class="field"><span class="lbl">Node ID</span>
            <input type="text" [(ngModel)]="nodeDraft.nodeId" name="nodeId" placeholder="e.g. marauder_life_1" required></label>
          <label class="field"><span class="lbl">Name</span>
            <input type="text" [(ngModel)]="nodeDraft.name" name="nodeName" required></label>
          <div class="grid two">
            <label class="field"><span class="lbl">X</span>
              <input type="number" step="10" [(ngModel)]="nodeDraft.x" name="nodeX"></label>
            <label class="field"><span class="lbl">Y</span>
              <input type="number" step="10" [(ngModel)]="nodeDraft.y" name="nodeY"></label>
          </div>
          <label class="field"><span class="lbl">Type</span>
            <select [(ngModel)]="nodeDraft.type" name="nodeType">
              <option value="normal">Normal</option>
              <option value="notable">Notable</option>
              <option value="keystone">Keystone</option>
              <option value="starting">Starting</option>
              <option value="ascendancy">Ascendancy</option>
            </select></label>
          <label class="field row" style="gap:8px"><input type="checkbox" [(ngModel)]="nodeDraft.isStarting" name="nodeStarting"><span class="lbl" style="margin:0">Starting node</span></label>
          <label class="field"><span class="lbl">Description</span>
            <textarea [(ngModel)]="nodeDraft.description" name="nodeDesc"></textarea></label>
          <label class="field"><span class="lbl">Stat modifiers (JSON list)</span>
            <textarea [(ngModel)]="nodeDraft.statModifiersStr" name="nodeMods" placeholder='[{"stat": "Max Life", "value": 5, "pct": true}]'></textarea></label>
          @if (nodeErrors().length) {
            <div class="msg err"><ul>@for (e of nodeErrors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="closeNodeDialog()">Cancel</button>
            <button type="submit" class="btn" id="saveTalentNode">{{ editingNode() ? 'Save node' : 'Add node' }}</button>
          </div>
        </form>
      </div>
    }

    @if (connDialogOpen()) {
      <div class="sheet-backdrop" (click)="closeConnDialog()">
        <form class="sheet form" role="dialog" aria-modal="true" aria-label="Add link"
          (click)="$event.stopPropagation()" (ngSubmit)="saveConnection()">
          <h2>Add link</h2>
          <div class="grid two">
            <label class="field"><span class="lbl">From</span>
              <select [(ngModel)]="connDraft.fromNode" name="linkFrom">
                <option value="">-- Select --</option>
                @for (n of classNodes(); track n.id) { <option [value]="n.nodeId">{{ n.name }} ({{ n.nodeId }})</option> }
              </select></label>
            <label class="field"><span class="lbl">To</span>
              <select [(ngModel)]="connDraft.toNode" name="linkTo">
                <option value="">-- Select --</option>
                @for (n of classNodes(); track n.id) { <option [value]="n.nodeId">{{ n.name }} ({{ n.nodeId }})</option> }
              </select></label>
          </div>
          @if (connErrors().length) {
            <div class="msg err"><ul>@for (e of connErrors(); track $index) { <li>{{ e }}</li> }</ul></div>
          }
          <div class="actions">
            <button type="button" class="btn ghost" (click)="closeConnDialog()">Cancel</button>
            <button type="submit" class="btn" id="saveTalentLink">Add link</button>
          </div>
        </form>
      </div>
    }
  `,
  styles: [`
    .tree { width: 100%; height: 520px; background: #12121f; border-radius: 8px; touch-action: none; cursor: grab; user-select: none; display: block; }
    .tree:active { cursor: grabbing; }
    .node { cursor: pointer; }
    .node rect { fill: #1d2238; stroke: #4a5275; stroke-width: 1.5; }
    .node:hover rect { stroke: #8fb4ff; }
    .node.selected rect { stroke: #00ff88; stroke-width: 2.5; }
    .node[data-type="keystone"] rect { fill: #3b1d5a; }
    .node[data-type="notable"] rect { fill: #4a3317; }
    .node[data-type="starting"] rect { fill: #173d2c; }
    .node[data-type="ascendancy"] rect { fill: #17354a; }
    .node[data-type="jewel"] rect { fill: #3a2a4d; }
    .node text.name { fill: #eef2ff; font-size: 13px; font-weight: 600; }
    .node text.sub { fill: #8a93b8; font-size: 11px; }
    .link { stroke: #5b6690; stroke-width: 2; }
    .empty { fill: #8a93b8; font-size: 14px; }
  `]
})
export class GameTalentTreeTab {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);

  readonly id = input<string>('');
  readonly gameId = computed(() => Number(this.id()));
  readonly viewW = VIEW_W;
  readonly viewH = VIEW_H;
  readonly poeClasses = POE_CLASSES;
  readonly isPoe = computed(() => this.store.gameById(this.gameId())?.name === POE_NAME);

  readonly nodes = signal<TalentNode[]>([]);
  readonly connections = signal<TalentConnection[]>([]);
  readonly selectedClass = signal('');
  readonly selectedNode = signal<TalentNode | null>(null);
  readonly cam = signal({ cx: VIEW_W / 2, cy: VIEW_H / 2, zoom: 1 });
  sampleClass = 'Marauder';
  private drag: { x: number; y: number } | null = null;

  readonly nodeDialogOpen = signal(false);
  readonly editingNode = signal<TalentNode | null>(null);
  readonly nodeErrors = signal<string[]>([]);
  nodeDraft: TalentNodeDraft = blankNode();

  readonly connDialogOpen = signal(false);
  readonly connErrors = signal<string[]>([]);
  connDraft: TalentConnectionInput = { fromNode: '', toNode: '' };

  readonly classes = computed(() => [...new Set(this.nodes().map(n => n.heroClass))].sort());
  readonly classNodes = computed(() => this.nodes().filter(n => n.heroClass === this.selectedClass()));
  readonly classConnections = computed(() => this.connections().filter(c => c.heroClass === this.selectedClass()));

  // Links whose two ends are both on the screen; lines run between box centres.
  readonly links = computed(() => {
    const byId = new Map(this.classNodes().map(n => [n.nodeId, n]));
    return this.classConnections().flatMap(c => {
      const a = byId.get(c.fromNode), b = byId.get(c.toNode);
      return a && b ? [{ id: c.id, x1: a.x, y1: a.y, x2: b.x, y2: b.y }] : [];
    });
  });

  readonly viewBox = computed(() => {
    const c = this.cam();
    const w = VIEW_W / c.zoom, h = VIEW_H / c.zoom;
    return `${c.cx - w / 2} ${c.cy - h / 2} ${w} ${h}`;
  });

  // Names are drawn only when zoomed in enough to read them; a full passive tree stays readable as boxes.
  readonly labels = computed(() => this.cam().zoom >= 0.5);

  constructor() {
    effect(() => {
      const gid = this.gameId();
      untracked(() => { this.closeNodeDialog(); this.closeConnDialog(); this.selectedNode.set(null); this.load(gid); });
    });
  }

  async load(gid: number): Promise<void> {
    try {
      const [nodes, connections] = await Promise.all([this.store.talentNodes(gid), this.store.talentConnections(gid)]);
      this.nodes.set(nodes);
      this.connections.set(connections);
      if (!this.classes().includes(this.selectedClass())) {
        this.selectedClass.set(this.classes().includes('Passive Tree') ? 'Passive Tree' : (this.classes()[0] ?? ''));
      }
      this.fit();
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }

  selectClass(cls: string): void {
    this.selectedClass.set(cls);
    this.selectedNode.set(null);
    this.fit();
  }

  short(name: string): string {
    return name.length > 26 ? name.slice(0, 25) + '…' : name;
  }

  size(n: TalentNode): number {
    return BOX_SIZE[n.type] ?? 14;
  }

  linksOf(n: TalentNode): TalentConnection[] {
    return this.classConnections().filter(c => c.fromNode === n.nodeId || c.toNode === n.nodeId);
  }

  onNodeClick(event: MouseEvent, n: TalentNode): void {
    event.stopPropagation();
    this.selectedNode.set(n);
  }

  // ---- view: pan (drag), zoom (wheel or buttons), fit to the class ----
  onDown(event: PointerEvent): void {
    if ((event.target as Element).closest('.node')) return;
    this.drag = { x: event.clientX, y: event.clientY };
    (event.currentTarget as Element).setPointerCapture(event.pointerId);
  }

  onMove(event: PointerEvent): void {
    if (!this.drag) return;
    const svg = event.currentTarget as SVGSVGElement;
    const c = this.cam();
    const r = svg.getBoundingClientRect();
    const scale = Math.min(r.width / (VIEW_W / c.zoom), r.height / (VIEW_H / c.zoom));
    const dx = event.clientX - this.drag.x, dy = event.clientY - this.drag.y;
    this.drag = { x: event.clientX, y: event.clientY };
    this.cam.set({ ...c, cx: c.cx - dx / scale, cy: c.cy - dy / scale });
  }

  onUp(): void {
    this.drag = null;
  }

  onWheel(event: WheelEvent): void {
    event.preventDefault();
    this.zoomBy(event.deltaY > 0 ? 0.9 : 1.1);
  }

  zoomBy(factor: number): void {
    const c = this.cam();
    this.cam.set({ ...c, zoom: Math.min(4, Math.max(0.02, c.zoom * factor)) });
  }

  // Frames the selected class. A very large class (the full passive tree) is framed at a readable zoom instead.
  fit(): void {
    const ns = this.classNodes();
    if (!ns.length) { this.cam.set({ cx: VIEW_W / 2, cy: VIEW_H / 2, zoom: 1 }); return; }
    const minX = Math.min(...ns.map(n => n.x)) - 30;
    const maxX = Math.max(...ns.map(n => n.x)) + 30;
    const minY = Math.min(...ns.map(n => n.y)) - 30;
    const maxY = Math.max(...ns.map(n => n.y)) + 30;
    let zoom = Math.min(VIEW_W / (maxX - minX), VIEW_H / (maxY - minY), 2);
    if (ns.length > 400) zoom = Math.max(zoom, 0.12);
    this.cam.set({ cx: (minX + maxX) / 2, cy: (minY + maxY) / 2, zoom });
  }

  // ---- nodes ----
  openNewNode(): void {
    this.editingNode.set(null);
    this.nodeDraft = { ...blankNode(), heroClass: this.selectedClass() };
    this.nodeErrors.set([]);
    this.nodeDialogOpen.set(true);
  }

  editNode(node: TalentNode): void {
    this.editingNode.set(node);
    this.nodeDraft = {
      nodeId: node.nodeId, name: node.name, description: node.description, x: node.x, y: node.y,
      type: node.type, statModifiers: node.statModifiers, statModifiersStr: JSON.stringify(node.statModifiers),
      isStarting: node.isStarting, heroClass: node.heroClass
    };
    this.nodeErrors.set([]);
    this.nodeDialogOpen.set(true);
  }

  closeNodeDialog(): void {
    this.nodeDialogOpen.set(false);
    this.editingNode.set(null);
    this.nodeErrors.set([]);
  }

  async saveNode(): Promise<void> {
    const current = this.editingNode();
    const errors: string[] = [];
    let statModifiers: unknown = [];
    const raw = this.nodeDraft.statModifiersStr.trim();
    if (raw) {
      try { statModifiers = JSON.parse(raw); } catch { errors.push('Stat modifiers must be valid JSON.'); }
    }
    if (!this.nodeDraft.heroClass.trim()) errors.push('Class is required.');
    if (errors.length) { this.nodeErrors.set(errors); return; }
    const input: TalentNodeInput = {
      nodeId: this.nodeDraft.nodeId.trim(), name: this.nodeDraft.name.trim(), description: this.nodeDraft.description,
      x: Number(this.nodeDraft.x) || 0, y: Number(this.nodeDraft.y) || 0, type: this.nodeDraft.type,
      statModifiers: statModifiers as any[], isStarting: this.nodeDraft.isStarting
    };
    try {
      if (current) await this.store.updateTalentNode(current.id, input);
      else await this.store.createTalentNode(this.gameId(), this.nodeDraft.heroClass.trim(), input);
      this.ui.toast(current ? 'Node saved' : 'Node added');
      this.closeNodeDialog();
      await this.load(this.gameId());
    } catch (e) {
      this.nodeErrors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  deleteNode(node: TalentNode): void {
    this.ui.confirm('Delete "' + node.name + '"?', 'Its links are removed too.', 'Delete', async () => {
      try {
        for (const c of this.linksOf(node)) await this.store.deleteTalentConnection(c.id);
        await this.store.deleteTalentNode(node.id);
        this.selectedNode.set(null);
        this.ui.toast('Deleted "' + node.name + '"');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }

  // ---- links ----
  openConnDialog(): void {
    this.connDraft = { fromNode: '', toNode: '' };
    this.connErrors.set([]);
    this.connDialogOpen.set(true);
  }

  closeConnDialog(): void {
    this.connDialogOpen.set(false);
    this.connErrors.set([]);
  }

  async saveConnection(): Promise<void> {
    const { fromNode, toNode } = this.connDraft;
    const errors: string[] = [];
    if (!fromNode || !toNode) errors.push('Choose both ends of the link.');
    if (fromNode && fromNode === toNode) errors.push('A link needs two different nodes.');
    const exists = this.classConnections().some(c =>
      (c.fromNode === fromNode && c.toNode === toNode) || (c.fromNode === toNode && c.toNode === fromNode));
    if (exists) errors.push('These two nodes are already linked.');
    if (errors.length) { this.connErrors.set(errors); return; }
    try {
      await this.store.createTalentConnection(this.gameId(), this.selectedClass(), { fromNode, toNode });
      this.ui.toast('Link added');
      this.closeConnDialog();
      await this.load(this.gameId());
    } catch (e) {
      this.connErrors.set((e as Error).message.split('. ').filter(Boolean));
    }
  }

  deleteLink(c: TalentConnection): void {
    this.ui.confirm('Remove this link?', c.fromNode + ' → ' + c.toNode, 'Remove', async () => {
      try {
        await this.store.deleteTalentConnection(c.id);
        this.ui.toast('Link removed');
        await this.load(this.gameId());
      } catch (e) {
        this.ui.toast((e as Error).message);
      }
    });
  }

  // ---- Path of Exile sample layout ----
  async addSample(): Promise<void> {
    const cls = this.sampleClass;
    try {
      for (const c of this.connections().filter(x => x.heroClass === cls)) await this.store.deleteTalentConnection(c.id);
      for (const n of this.nodes().filter(x => x.heroClass === cls)) await this.store.deleteTalentNode(n.id);
      for (const n of getPoESampleNodes(cls)) await this.store.createTalentNode(this.gameId(), cls, spread(n));
      for (const c of getPoESampleConnections(cls)) await this.store.createTalentConnection(this.gameId(), cls, c);
      this.ui.toast('Sample tree added for ' + cls);
      this.selectedClass.set(cls);
      this.selectedNode.set(null);
      await this.load(this.gameId());
    } catch (e) {
      this.ui.toast((e as Error).message);
    }
  }
}

// Sample coordinates are spaced for a compact layout; spread them so the boxes do not overlap.
function spread(n: TalentNodeInput): TalentNodeInput {
  return { ...n, x: 500 + (n.x - 400) * 3.2, y: 280 + (n.y - 400) * 3.2 };
}

function blankNode(): TalentNodeDraft {
  return { nodeId: '', name: '', description: '', x: 0, y: 0, type: 'normal', statModifiers: [], statModifiersStr: '[]', isStarting: false, heroClass: '' };
}

function getPoESampleNodes(className: string): TalentNodeInput[] {
  const baseNodes: Record<string, TalentNodeInput[]> = {
    'Marauder': [
      { nodeId: 'marauder_start', name: 'Marauder Start', description: 'Starting node for Marauder', x: 400, y: 400, type: 'starting', statModifiers: [], isStarting: true },
      { nodeId: 'marauder_life_1', name: 'Increased Maximum Life', description: '+5% Maximum Life', x: 300, y: 350, type: 'normal', statModifiers: [{stat: 'Max Life', value: 5, pct: true}], isStarting: false },
      { nodeId: 'marauder_life_2', name: 'Increased Maximum Life', description: '+5% Maximum Life', x: 250, y: 300, type: 'normal', statModifiers: [{stat: 'Max Life', value: 5, pct: true}], isStarting: false },
      { nodeId: 'marauder_str_1', name: 'Strength', description: '+10 Strength', x: 350, y: 300, type: 'normal', statModifiers: [{stat: 'Strength', value: 10, pct: false}], isStarting: false },
      { nodeId: 'marauder_melee_1', name: 'Melee Physical Damage', description: '+12% Melee Physical Damage', x: 300, y: 250, type: 'notable', statModifiers: [{stat: 'Melee Phys Dmg', value: 12, pct: true}], isStarting: false },
      { nodeId: 'marauder_armour_1', name: 'Armour', description: '+8% Armour', x: 450, y: 350, type: 'normal', statModifiers: [{stat: 'Armour', value: 8, pct: true}], isStarting: false },
      { nodeId: 'marauder_regen_1', name: 'Life Regeneration', description: '+0.4% Life Regenerated per Second', x: 450, y: 450, type: 'normal', statModifiers: [{stat: 'Life Regen', value: 0.4, pct: true}], isStarting: false },
      { nodeId: 'marauder_keystone', name: 'Unwavering Stance', description: 'Cannot be Stunned. 50% reduced Evasion. 50% increased Melee Damage', x: 500, y: 400, type: 'keystone', statModifiers: [], isStarting: false },
    ],
    'Ranger': [
      { nodeId: 'ranger_start', name: 'Ranger Start', description: 'Starting node for Ranger', x: 400, y: 400, type: 'starting', statModifiers: [], isStarting: true },
      { nodeId: 'ranger_dex_1', name: 'Dexterity', description: '+10 Dexterity', x: 450, y: 350, type: 'normal', statModifiers: [{stat: 'Dexterity', value: 10, pct: false}], isStarting: false },
      { nodeId: 'ranger_evasion_1', name: 'Evasion', description: '+8% Evasion Rating', x: 500, y: 300, type: 'normal', statModifiers: [{stat: 'Evasion', value: 8, pct: true}], isStarting: false },
      { nodeId: 'ranger_proj_1', name: 'Projectile Damage', description: '+12% Projectile Damage', x: 500, y: 450, type: 'notable', statModifiers: [{stat: 'Projectile Dmg', value: 12, pct: true}], isStarting: false },
      { nodeId: 'ranger_bow_1', name: 'Bow Damage', description: '+15% Damage with Bows', x: 450, y: 500, type: 'normal', statModifiers: [{stat: 'Bow Dmg', value: 15, pct: true}], isStarting: false },
      { nodeId: 'ranger_attack_speed_1', name: 'Attack Speed', description: '+5% Attack Speed', x: 350, y: 450, type: 'normal', statModifiers: [{stat: 'Attack Speed', value: 5, pct: true}], isStarting: false },
      { nodeId: 'ranger_keystone', name: 'Point Blank', description: 'Projectiles deal up to 30% more Damage at start, less at distance', x: 300, y: 400, type: 'keystone', statModifiers: [], isStarting: false },
    ],
    'Witch': [
      { nodeId: 'witch_start', name: 'Witch Start', description: 'Starting node for Witch', x: 400, y: 400, type: 'starting', statModifiers: [], isStarting: true },
      { nodeId: 'witch_int_1', name: 'Intelligence', description: '+10 Intelligence', x: 350, y: 350, type: 'normal', statModifiers: [{stat: 'Intelligence', value: 10, pct: false}], isStarting: false },
      { nodeId: 'witch_spell_dmg_1', name: 'Spell Damage', description: '+12% Spell Damage', x: 300, y: 300, type: 'notable', statModifiers: [{stat: 'Spell Dmg', value: 12, pct: true}], isStarting: false },
      { nodeId: 'witch_mana_1', name: 'Mana', description: '+5% Maximum Mana', x: 450, y: 350, type: 'normal', statModifiers: [{stat: 'Max Mana', value: 5, pct: true}], isStarting: false },
      { nodeId: 'witch_es_1', name: 'Energy Shield', description: '+8% Energy Shield', x: 450, y: 450, type: 'normal', statModifiers: [{stat: 'Energy Shield', value: 8, pct: true}], isStarting: false },
      { nodeId: 'witch_cold_1', name: 'Cold Damage', description: '+15% Cold Damage', x: 350, y: 500, type: 'normal', statModifiers: [{stat: 'Cold Dmg', value: 15, pct: true}], isStarting: false },
      { nodeId: 'witch_keystone', name: 'Chaos Inoculation', description: 'Maximum Life is 1. Immune to Chaos Damage', x: 300, y: 400, type: 'keystone', statModifiers: [], isStarting: false },
    ],
    'Duelist': [
      { nodeId: 'duelist_start', name: 'Duelist Start', description: 'Starting node for Duelist', x: 400, y: 400, type: 'starting', statModifiers: [], isStarting: true },
      { nodeId: 'duelist_str_1', name: 'Strength', description: '+10 Strength', x: 350, y: 350, type: 'normal', statModifiers: [{stat: 'Strength', value: 10, pct: false}], isStarting: false },
      { nodeId: 'duelist_dex_1', name: 'Dexterity', description: '+10 Dexterity', x: 450, y: 350, type: 'normal', statModifiers: [{stat: 'Dexterity', value: 10, pct: false}], isStarting: false },
      { nodeId: 'duelist_bleed_1', name: 'Bleed Damage', description: '+20% Bleed Damage', x: 300, y: 300, type: 'notable', statModifiers: [{stat: 'Bleed Dmg', value: 20, pct: true}], isStarting: false },
      { nodeId: 'duelist_block_1', name: 'Block Chance', description: '+3% Block Chance', x: 500, y: 300, type: 'normal', statModifiers: [{stat: 'Block', value: 3, pct: true}], isStarting: false },
      { nodeId: 'duelist_keystone', name: 'Acrobatics', description: '30% Chance to Dodge Attacks. 50% less Armour and Energy Shield', x: 500, y: 450, type: 'keystone', statModifiers: [], isStarting: false },
    ],
    'Templar': [
      { nodeId: 'templar_start', name: 'Templar Start', description: 'Starting node for Templar', x: 400, y: 400, type: 'starting', statModifiers: [], isStarting: true },
      { nodeId: 'templar_str_1', name: 'Strength', description: '+10 Strength', x: 350, y: 350, type: 'normal', statModifiers: [{stat: 'Strength', value: 10, pct: false}], isStarting: false },
      { nodeId: 'templar_int_1', name: 'Intelligence', description: '+10 Intelligence', x: 450, y: 350, type: 'normal', statModifiers: [{stat: 'Intelligence', value: 10, pct: false}], isStarting: false },
      { nodeId: 'templar_ele_1', name: 'Elemental Damage', description: '+12% Elemental Damage', x: 300, y: 300, type: 'notable', statModifiers: [{stat: 'Elemental Dmg', value: 12, pct: true}], isStarting: false },
      { nodeId: 'templar_armour_es_1', name: 'Armour and Energy Shield', description: '+8% Armour and Energy Shield', x: 500, y: 300, type: 'normal', statModifiers: [{stat: 'Armour & ES', value: 8, pct: true}], isStarting: false },
      { nodeId: 'templar_keystone', name: 'Divine Flesh', description: '50% of Chaos Damage taken as Elemental Damage', x: 300, y: 400, type: 'keystone', statModifiers: [], isStarting: false },
    ],
    'Shadow': [
      { nodeId: 'shadow_start', name: 'Shadow Start', description: 'Starting node for Shadow', x: 400, y: 400, type: 'starting', statModifiers: [], isStarting: true },
      { nodeId: 'shadow_dex_1', name: 'Dexterity', description: '+10 Dexterity', x: 450, y: 350, type: 'normal', statModifiers: [{stat: 'Dexterity', value: 10, pct: false}], isStarting: false },
      { nodeId: 'shadow_int_1', name: 'Intelligence', description: '+10 Intelligence', x: 350, y: 350, type: 'normal', statModifiers: [{stat: 'Intelligence', value: 10, pct: false}], isStarting: false },
      { nodeId: 'shadow_crit_1', name: 'Critical Strike Chance', description: '+20% Critical Strike Chance', x: 300, y: 300, type: 'notable', statModifiers: [{stat: 'Crit Chance', value: 20, pct: true}], isStarting: false },
      { nodeId: 'shadow_chaos_1', name: 'Chaos Damage', description: '+15% Chaos Damage', x: 500, y: 300, type: 'normal', statModifiers: [{stat: 'Chaos Dmg', value: 15, pct: true}], isStarting: false },
      { nodeId: 'shadow_keystone', name: 'Ghost Reaver', description: 'Life Leech applies to Energy Shield', x: 500, y: 450, type: 'keystone', statModifiers: [], isStarting: false },
    ],
    'Scion': [
      { nodeId: 'scion_start', name: 'Scion Start', description: 'Starting node for Scion', x: 400, y: 400, type: 'starting', statModifiers: [], isStarting: true },
      { nodeId: 'scion_all_1', name: 'All Attributes', description: '+10 to all Attributes', x: 400, y: 320, type: 'normal', statModifiers: [{stat: 'All Attributes', value: 10, pct: false}], isStarting: false },
      { nodeId: 'scion_life_1', name: 'Life', description: '+5% Maximum Life', x: 350, y: 380, type: 'normal', statModifiers: [{stat: 'Max Life', value: 5, pct: true}], isStarting: false },
      { nodeId: 'scion_mana_1', name: 'Mana', description: '+5% Maximum Mana', x: 450, y: 380, type: 'normal', statModifiers: [{stat: 'Max Mana', value: 5, pct: true}], isStarting: false },
      { nodeId: 'scion_notable_1', name: 'Ascendant', description: 'Gain an Ascendancy class passive skill', x: 400, y: 500, type: 'notable', statModifiers: [], isStarting: false },
    ]
  };
  
  return baseNodes[className] || [];
}

function getPoESampleConnections(className: string): TalentConnectionInput[] {
  const baseConns: Record<string, TalentConnectionInput[]> = {
    'Marauder': [
      { fromNode: 'marauder_start', toNode: 'marauder_life_1' },
      { fromNode: 'marauder_life_1', toNode: 'marauder_life_2' },
      { fromNode: 'marauder_life_1', toNode: 'marauder_str_1' },
      { fromNode: 'marauder_str_1', toNode: 'marauder_melee_1' },
      { fromNode: 'marauder_life_1', toNode: 'marauder_armour_1' },
      { fromNode: 'marauder_armour_1', toNode: 'marauder_regen_1' },
      { fromNode: 'marauder_regen_1', toNode: 'marauder_keystone' },
    ],
    'Ranger': [
      { fromNode: 'ranger_start', toNode: 'ranger_dex_1' },
      { fromNode: 'ranger_dex_1', toNode: 'ranger_evasion_1' },
      { fromNode: 'ranger_evasion_1', toNode: 'ranger_proj_1' },
      { fromNode: 'ranger_dex_1', toNode: 'ranger_bow_1' },
      { fromNode: 'ranger_bow_1', toNode: 'ranger_attack_speed_1' },
      { fromNode: 'ranger_dex_1', toNode: 'ranger_keystone' },
    ],
    'Witch': [
      { fromNode: 'witch_start', toNode: 'witch_int_1' },
      { fromNode: 'witch_int_1', toNode: 'witch_spell_dmg_1' },
      { fromNode: 'witch_int_1', toNode: 'witch_mana_1' },
      { fromNode: 'witch_mana_1', toNode: 'witch_es_1' },
      { fromNode: 'witch_es_1', toNode: 'witch_cold_1' },
      { fromNode: 'witch_int_1', toNode: 'witch_keystone' },
    ],
    'Duelist': [
      { fromNode: 'duelist_start', toNode: 'duelist_str_1' },
      { fromNode: 'duelist_str_1', toNode: 'duelist_bleed_1' },
      { fromNode: 'duelist_start', toNode: 'duelist_dex_1' },
      { fromNode: 'duelist_dex_1', toNode: 'duelist_block_1' },
      { fromNode: 'duelist_block_1', toNode: 'duelist_keystone' },
    ],
    'Templar': [
      { fromNode: 'templar_start', toNode: 'templar_str_1' },
      { fromNode: 'templar_str_1', toNode: 'templar_ele_1' },
      { fromNode: 'templar_start', toNode: 'templar_int_1' },
      { fromNode: 'templar_int_1', toNode: 'templar_armour_es_1' },
      { fromNode: 'templar_armour_es_1', toNode: 'templar_keystone' },
    ],
    'Shadow': [
      { fromNode: 'shadow_start', toNode: 'shadow_dex_1' },
      { fromNode: 'shadow_dex_1', toNode: 'shadow_crit_1' },
      { fromNode: 'shadow_start', toNode: 'shadow_int_1' },
      { fromNode: 'shadow_int_1', toNode: 'shadow_chaos_1' },
      { fromNode: 'shadow_chaos_1', toNode: 'shadow_keystone' },
    ],
    'Scion': [
      { fromNode: 'scion_start', toNode: 'scion_all_1' },
      { fromNode: 'scion_all_1', toNode: 'scion_life_1' },
      { fromNode: 'scion_all_1', toNode: 'scion_mana_1' },
      { fromNode: 'scion_all_1', toNode: 'scion_notable_1' },
    ]
  };
  
  return baseConns[className] || [];
}

