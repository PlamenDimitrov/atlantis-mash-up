import { Component, inject, signal } from '@angular/core';
import { WorkbenchStore, STORE_KEY } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

// Data: export everything as JSON, import a validated file, or reset to defaults.
@Component({
  selector: 'app-data',
  template: `
    <div class="page-head"><h1>Data</h1></div>

    <section class="card">
      <h2>Export</h2>
      <p class="small">Downloads everything: reference games, My Game, weights, selected games and saved ideas.</p>
      <button class="btn" (click)="exportFile()">Export JSON</button>
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Import</h2>
      <p class="small">The file is validated first. If it is valid, it replaces the games and the saved data it contains. If it is not valid, nothing changes.</p>
      <input type="file" accept=".json,application/json" (change)="onFile($event)" aria-label="Import file">
      @if (importErrors().length) {
        <div class="msg err" role="alert">Import failed. Nothing was changed.
          <ul>@for (e of importErrors(); track $index) { <li>{{ e }}</li> }</ul></div>
      }
      @if (importOk()) { <div class="msg ok">{{ importOk() }}</div> }
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Reset to defaults</h2>
      <p class="small">Restores the researched games (Diablo II: Resurrected, Path of Exile, Diablo Immortal) and default sliders and weights. Clears your edits, added games, saved ideas and My Game content.</p>
      <button class="btn danger" (click)="askReset()">Reset to defaults</button>
    </section>

    <section class="card" style="margin-top:12px">
      <h2>About the data</h2>
      <p class="small">Edits are saved in this browser under the key <code>{{ storeKey }}</code>. The old placeholder sample games are removed on load and on import.</p>
    </section>
  `
})
export class DataPage {
  private readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);
  readonly storeKey = STORE_KEY;
  readonly importErrors = signal<string[]>([]);
  readonly importOk = signal('');

  exportFile(): void {
    const blob = new Blob([this.store.exportJson()], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'arpg-workbench-' + new Date().toISOString().slice(0, 10) + '.json';
    document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 500);
  }

  onFile(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files && input.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const res = this.store.importText(String(reader.result));
      input.value = '';
      if (!res.ok) { this.importOk.set(''); this.importErrors.set(res.errors.slice(0, 25)); return; }
      this.importErrors.set([]);
      this.importOk.set('Imported ' + res.count + ' games.');
      this.ui.toast('Import complete');
    };
    reader.onerror = () => this.importErrors.set(['Could not read the file.']);
    reader.readAsText(file);
  }

  askReset(): void {
    this.ui.confirm('Reset to defaults?', 'This clears your edits, added games, saved ideas and My Game content. Export first if you want to keep them.', 'Reset', () => {
      this.store.reset();
      this.importOk.set(''); this.importErrors.set([]);
      this.ui.toast('Restored defaults');
    });
  }
}
