import { Injectable, signal } from '@angular/core';

/**
 * How often the live pages (Mobs, Map) ask the server. Kept in the browser, so it survives a reload.
 * Nothing is asked while the browser tab is hidden, or while the rate is "paused": a slow link or a busy PC can turn it down.
 */
@Injectable({ providedIn: 'root' })
export class RefreshRate {
  readonly options = [
    { label: '1 s', ms: 1000 },
    { label: '3 s', ms: 3000 },
    { label: '10 s', ms: 10000 },
    { label: 'Paused', ms: 0 },
  ];
  readonly ms = signal(Number(localStorage.getItem('refreshMs') ?? 3000));

  set(ms: number): void {
    this.ms.set(ms);
    localStorage.setItem('refreshMs', String(ms));
  }

  /** Calls load now and then at the chosen rate, until the returned function is called. */
  every(load: () => Promise<void>): () => void {
    let busy = false;
    let last = 0;
    const run = async () => {
      if (busy) return;
      busy = true;
      last = Date.now();
      try { await load(); } finally { busy = false; }
    };
    const timer = setInterval(() => {
      const ms = this.ms();
      if (ms > 0 && !document.hidden && Date.now() - last >= ms) void run();   // never two requests at once
    }, 250);
    void run();
    return () => clearInterval(timer);
  }
}
