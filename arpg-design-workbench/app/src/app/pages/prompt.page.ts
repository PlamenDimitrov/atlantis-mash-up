import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import Core from '../core/workbench-core';
import { WorkbenchStore } from '../services/workbench.store';
import { UiService } from '../services/ui.service';

const C: any = Core;
const Prompt = C.Prompt;

// AI Prompt: builds the text and the fixed JSON for the chosen category, validates it, and copies it.
@Component({
  selector: 'app-prompt',
  imports: [FormsModule],
  template: `
    <div class="page-head"><h1>AI Prompt</h1><p class="muted small" style="margin:0">Builds a prompt from your sliders, the closest references and the detected conflicts.</p></div>

    <section class="card">
      <div class="grid two">
        <label class="field" style="margin:0"><span class="lbl">Category</span>
          <select [ngModel]="store.state().promptCategory" (ngModelChange)="setCategory($event)" name="category">
            @for (c of store.categories; track c) { <option [value]="c">{{ c }}</option> }
          </select></label>
        <label class="field" style="margin:0"><span class="lbl">Item examples per game</span>
          <input type="number" min="0" max="500" step="1" [ngModel]="store.state().promptExamples" (ngModelChange)="setExamples($event)" name="examples"></label>
      </div>
      <div class="row" style="margin-top:12px">
        <button class="btn ghost" (click)="regen()">Regenerate</button>
        <button class="btn" id="copyPrompt" (click)="copy()">Copy prompt</button>
      </div>
      @if (validation().length) {
        <div class="msg err">Generated JSON failed validation:<ul>@for (e of validation(); track $index) { <li>{{ e }}</li> }</ul></div>
      } @else {
        <div class="msg ok">JSON valid against schema {{ schemaId }}.</div>
      }
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Prompt text</h2>
      <pre id="promptText">{{ text() }}</pre>
      <h2 style="margin-top:14px">JSON</h2>
      <pre id="promptJson">{{ json() }}</pre>
      <details class="fold" style="margin-top:8px"><summary>JSON schema (fixed, {{ schemaId }})</summary>
        <pre>{{ schemaDoc }}</pre></details>
    </section>

    <section class="card" style="margin-top:12px">
      <h2>Saved ideas</h2>
      <textarea id="savedIdeas" style="min-height:180px" placeholder="Paste AI answers, sketch ideas…"
        [ngModel]="store.state().ideas" (ngModelChange)="store.setIdeas($event)" name="ideas"></textarea>
      <p class="tiny muted">Saves to local storage as you type.</p>
    </section>
  `
})
export class PromptPage {
  readonly store = inject(WorkbenchStore);
  private readonly ui = inject(UiService);
  readonly schemaId: string = Prompt.SCHEMA_ID;
  readonly schemaDoc = JSON.stringify(Prompt.SCHEMA_DOC, null, 2);
  readonly regenCount = signal(0);

  // Rebuilt on every change and on Regenerate (new timestamp).
  private readonly built = computed(() => {
    this.regenCount();
    const s = this.store.state();
    const payload = Prompt.buildPayload(s, s.promptCategory, new Date().toISOString(), (globalThis as any).ARPGWB_CATALOG);
    const json = JSON.stringify(payload, null, 2);
    const errs: string[] = Prompt.validatePayload(JSON.parse(json));
    return { payload, json, errs, text: Prompt.buildText(payload) };
  });
  readonly json = computed(() => (this.built().errs.length ? '' : this.built().json));
  readonly text = computed(() => (this.built().errs.length ? '' : this.built().text));
  readonly validation = computed(() => this.built().errs);

  setCategory(c: string): void { this.store.setPromptCategory(c); }
  setExamples(n: number): void {
    const v = Math.max(0, Math.min(500, Math.floor(Number(n) || 0)));
    this.store.setPromptExamples(v);
  }
  regen(): void { this.regenCount.update(n => n + 1); }

  copy(): void {
    if (!this.text()) return;
    const combined = this.text() + '\n\n```json\n' + this.json() + '\n```\n';
    const fallback = () => {
      const ta = document.createElement('textarea');
      ta.value = combined; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); this.ui.toast('Prompt copied'); }
      catch { this.ui.toast('Copy failed: select the text and copy manually'); }
      ta.remove();
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(combined).then(() => this.ui.toast('Prompt copied'), fallback);
    } else {
      fallback();
    }
  }
}
