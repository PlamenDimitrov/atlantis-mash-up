// Small presentation helpers shared by pages.
export function statusClass(status: string): string {
  return status === 'researched' ? 'res' : status === 'user-edited' ? 'ue' : 'nr';
}

export function fmtDate(iso: string | null | undefined): string {
  if (!iso) return 'never';
  const d = new Date(iso);
  return isNaN(d.getTime()) ? iso : d.toLocaleString();
}

export function hostOf(url: string): string {
  try { return new URL(url).host.replace(/^www\./, ''); } catch { return url; }
}

export function isHttpUrl(url: string): boolean {
  return url === '' || /^https?:\/\/\S+$/i.test(url);
}

// Average of a damage range such as "10-20", for sorting the item catalog.
export function avgDamage(dmg: string | undefined): number {
  const m = /(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)/.exec(dmg || '');
  return m ? (Number(m[1]) + Number(m[2])) / 2 : -1;
}
