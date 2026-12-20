import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, OnDestroy, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';

/** WSM (the wsm/ folder) runs on Windows next to the server and only answers this PC. */
const WSM = 'http://127.0.0.1:8097/api';

interface Status {
  serverUp: boolean;
  exposed: boolean;
  address: string | null;
  until: string | null;
  httpPort: number;
  certificateNote: string;
  addresses: string[];
  allowed: string[];
  waiting: { ip: string; tries: number }[];
  stats: { requests: number; blocked: number; bytesIn: number; bytesOut: number; udpClients: number; tcpClients: number };
}

interface Devices {
  adb: { serial: string; state: string; model: string; reversed: boolean }[];
  announced: { name: string; kind: string; address: string }[];
  network: string[];
  packages: string[];
}

@Component({
  selector: 'app-network',
  imports: [FormsModule],
  template: `
    <main class="wide">
      @if (!status()) {
        <section>
          <h2>WSM is not running</h2>
          <p class="hint">Start <code>wsm/out/WSM.exe</code>. Its icon sits near the Windows clock, and this page connects by itself.</p>
        </section>
      }
      @if (status(); as s) {
        <section>
          <div class="title">
            <h2>Expose to my network
              @if (s.exposed) { <span class="online">open</span> } @else { <span class="tag">closed</span> }
            </h2>
            <span>
              Server {{ s.serverUp ? 'running' : 'stopped' }}
              <button type="button" [disabled]="busy()" (click)="server(!s.serverUp)">{{ s.serverUp ? 'Stop server' : 'Start server' }}</button>
            </span>
          </div>
          @if (s.exposed) {
            <p>Address for the phone: <code>{{ s.address }}</code> (HTTPS, port {{ s.httpPort }}). Closes by itself at {{ time(s.until) }}.</p>
            <div class="buttons"><button type="button" class="danger" (click)="post('gateway/stop', {})">Stop exposing</button></div>
          } @else {
            <div class="fields two">
              <label>This PC's address
                <select [(ngModel)]="ip">
                  @for (a of s.addresses; track a) { <option [value]="a">{{ a }}</option> }
                </select>
              </label>
              <label>Close after
                <select [(ngModel)]="minutes">
                  <option [ngValue]="30">30 minutes</option>
                  <option [ngValue]="120">2 hours</option>
                  <option [ngValue]="480">8 hours</option>
                </select>
              </label>
            </div>
            <div class="buttons">
              <button type="button" class="primary" [disabled]="!s.addresses.length" (click)="post('gateway/start', { ip: ip || s.addresses[0], minutes })">Start exposing</button>
            </div>
          }
          <p class="hint">Only the game gets through, never this admin page. Login and TCP are encrypted; UDP game traffic is not yet, so use your home network only.</p>
          <p class="hint">
            {{ s.stats.udpClients }} UDP and {{ s.stats.tcpClients }} TCP connections · in {{ size(s.stats.bytesIn) }} · out {{ size(s.stats.bytesOut) }} ·
            {{ s.stats.requests }} requests · {{ s.stats.blocked }} refused
          </p>

          @if (s.certificateNote) { <p class="hint">{{ s.certificateNote }}</p> }

          @if (s.waiting.length) {
            <h3>Waiting to be allowed</h3>
            @for (w of s.waiting; track w.ip) {
              <div class="slot"><span class="what"><strong>{{ w.ip }}</strong><small>{{ w.tries }} tries</small></span>
                <button type="button" class="primary" (click)="post('allow', { address: w.ip })">Allow</button></div>
            }
          }
          @if (s.allowed.length) {
            <h3>Allowed devices</h3>
            @for (a of s.allowed; track a) {
              <div class="slot worn"><span class="what"><strong>{{ a }}</strong></span>
                <button type="button" (click)="post('forget', { address: a })">Remove</button></div>
            }
          }
        </section>
      }
      @if (status() && devices(); as d) {
        <section>
          <h2>Phones (ADB)</h2>
          <p class="hint">"Play through ADB" needs no open port: the game keeps the address 127.0.0.1.</p>
          @for (p of d.adb; track p.serial) {
            <div class="slot">
              <span class="what"><strong>{{ p.model || p.serial }}</strong><small>{{ p.serial }} · {{ p.state }}</small></span>
              @if (p.state === 'device') {
                <button type="button" [class.primary]="p.reversed" (click)="post('adb/reverse', { serial: p.serial, on: !p.reversed })">
                  {{ p.reversed ? 'ADB play on' : 'Play through ADB' }}</button>
                <button type="button" [disabled]="busy() || !d.packages.length" (click)="post('adb/install', { serial: p.serial, apk: apk || d.packages[0] })">Install</button>
                <button type="button" (click)="post('adb/launch', { serial: p.serial })">Start game</button>
              }
              @if (p.serial.includes(':')) {
                <button type="button" (click)="post('adb/disconnect', { serial: p.serial })">Disconnect</button>
              }
            </div>
          } @empty {
            <p class="hint">No phone connected.</p>
          }
          @if (d.packages.length) {
            <div class="fields two">
              <label>Package to install
                <select [(ngModel)]="apk">
                  <option value="">Newest</option>
                  @for (f of d.packages; track f) { <option [value]="f">{{ f }}</option> }
                </select>
              </label>
            </div>
          } @else {
            <p class="hint">No .apk in package/out yet.</p>
          }

          <h3>Add a phone over Wi-Fi</h3>
          <p class="hint">On the phone: Developer options, Wireless debugging. Pair once, then connect.</p>
          @for (f of d.announced; track f.address + f.kind) {
            <div class="slot"><span class="what"><strong>{{ f.address }}</strong><small>found: {{ f.kind }}</small></span>
              <button type="button" (click)="f.kind === 'pairing' ? (pairAddress = f.address) : post('adb/connect', { address: f.address })">
                {{ f.kind === 'pairing' ? 'Use to pair' : 'Connect' }}</button></div>
          }
          <div class="give">
            <input [(ngModel)]="pairAddress" placeholder="Pairing IP:port" aria-label="Pairing address" />
            <input [(ngModel)]="code" placeholder="6-digit code" aria-label="Pairing code" inputmode="numeric" />
            <button type="button" (click)="post('adb/pair', { address: pairAddress.trim(), code: code.trim() })">Pair</button>
          </div>
          <div class="give">
            <input [(ngModel)]="connectAddress" placeholder="IP:port" aria-label="Device address" />
            <button type="button" (click)="post('adb/connect', { address: connectAddress.trim() })">Connect</button>
          </div>
          @if (d.network.length) {
            <p class="hint">Also seen on the network: {{ d.network.join(', ') }}</p>
          }
        </section>
      }
      @if (note(); as n) {
        <section><p role="status" [class.danger]="!n.ok">{{ n.message }}</p></section>
      }
    </main>
  `,
})
export class NetworkPage implements OnDestroy {
  private readonly http = inject(HttpClient);
  readonly status = signal<Status | null>(null);
  readonly devices = signal<Devices | null>(null);
  readonly note = signal<{ ok: boolean; message: string } | null>(null);
  readonly busy = signal(false);
  ip = '';
  minutes = 120;
  apk = '';
  pairAddress = '';
  code = '';
  connectAddress = '';
  private ticks = 0;
  private listing = false;
  private readonly timer = setInterval(() => void this.poll(), 2000);

  constructor() {
    void this.poll();
  }

  ngOnDestroy(): void {
    clearInterval(this.timer);
  }

  private async poll(): Promise<void> {
    try {
      const s = await firstValueFrom(this.http.get<Status>(`${WSM}/status`));
      if (!this.ip || !s.addresses.includes(this.ip)) this.ip = s.addresses[0] ?? '';
      this.status.set(s);
      if (this.ticks++ % 5 === 0) await this.list();
    } catch {
      this.status.set(null);
      this.ticks = 0;
    }
  }

  /** Slower than the status: it runs adb. */
  private async list(): Promise<void> {
    if (this.listing) return;
    this.listing = true;
    try {
      this.devices.set(await firstValueFrom(this.http.get<Devices>(`${WSM}/devices`)));
    } finally {
      this.listing = false;
    }
  }

  server(start: boolean): void {
    void this.post('server', { start });
  }

  async post(path: string, body: object): Promise<void> {
    this.busy.set(true);
    this.note.set(null);
    try {
      this.note.set(await firstValueFrom(this.http.post<{ ok: boolean; message: string }>(`${WSM}/${path}`, body, { headers: { 'X-WSM': '1' } })));
    } catch (e) {
      const message = e instanceof HttpErrorResponse ? (e.error?.message ?? e.message) : String(e);
      this.note.set({ ok: false, message });
    } finally {
      this.busy.set(false);
      await this.poll();
      await this.list().catch(() => undefined);
    }
  }

  time(until: string | null): string {
    return until ? new Date(until).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '';
  }

  size(bytes: number): string {
    return bytes < 1024 * 1024 ? `${Math.round(bytes / 1024)} KB` : `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  }
}
