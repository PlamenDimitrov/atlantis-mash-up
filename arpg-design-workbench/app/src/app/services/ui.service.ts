import { Injectable, signal } from '@angular/core';

export interface ConfirmRequest { title: string; message: string; okLabel: string; onOk: () => void; }

// Toast and confirm dialog state. The shell renders them, so any page can ask for them.
@Injectable({ providedIn: 'root' })
export class UiService {
  readonly toastMessage = signal<string | null>(null);
  readonly confirmRequest = signal<ConfirmRequest | null>(null);
  private toastTimer: ReturnType<typeof setTimeout> | undefined;

  toast(message: string): void {
    this.toastMessage.set(message);
    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => this.toastMessage.set(null), 2600);
  }

  confirm(title: string, message: string, okLabel: string, onOk: () => void): void {
    this.confirmRequest.set({ title, message, okLabel, onOk });
  }

  answer(ok: boolean): void {
    const req = this.confirmRequest();
    this.confirmRequest.set(null);
    if (ok && req) req.onOk();
  }
}
