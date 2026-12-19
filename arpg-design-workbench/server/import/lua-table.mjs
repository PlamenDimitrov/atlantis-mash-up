// Reads the data tables of a decompiled Lua client: `local cfg_X = { { key = value, ... }, ... }`.
// Handles the subset those files use: tables, strings (with \ddd byte escapes), numbers, true/false/nil,
// comments. Does not run Lua code: an entry that uses anything else is reported and skipped.
export function readLuaList(text) {
  const start = text.indexOf('{');
  if (start < 0) throw new Error('No table found');
  const p = new Parser(text, start);
  const list = p.parseTable();
  return { items: list.arr, skipped: p.skipped };
}

class Parser {
  constructor(s, pos) {
    this.s = s;
    this.pos = pos;
    this.skipped = 0;
  }

  fail(msg) {
    const line = this.s.slice(0, this.pos).split('\n').length;
    throw new Error(`${msg} at line ${line}`);
  }

  skipWs() {
    const s = this.s;
    for (;;) {
      const c = s[this.pos];
      if (c === ' ' || c === '\t' || c === '\r' || c === '\n') { this.pos++; continue; }
      if (c === '-' && s[this.pos + 1] === '-') {
        if (s[this.pos + 2] === '[' && /^\[=*\[/.test(s.slice(this.pos + 2, this.pos + 12))) {
          const close = s.indexOf(']]', this.pos);
          this.pos = close < 0 ? s.length : close + 2;
        } else {
          const eol = s.indexOf('\n', this.pos);
          this.pos = eol < 0 ? s.length : eol + 1;
        }
        continue;
      }
      return;
    }
  }

  parseValue() {
    this.skipWs();
    const s = this.s;
    const c = s[this.pos];
    if (c === '{') return this.parseTable();
    if (c === '"' || c === "'") return this.parseString();
    if (c === '-' || (c >= '0' && c <= '9')) {
      const m = /-?\d+(\.\d+)?([eE][-+]?\d+)?/y;
      m.lastIndex = this.pos;
      const r = m.exec(s);
      if (!r) this.fail('Bad number');
      this.pos = m.lastIndex;
      return Number(r[0]);
    }
    const word = /[A-Za-z_][A-Za-z0-9_]*/y;
    word.lastIndex = this.pos;
    const w = word.exec(s);
    if (w) {
      this.pos = word.lastIndex;
      if (w[0] === 'true') return true;
      if (w[0] === 'false') return false;
      if (w[0] === 'nil') return null;
      this.fail(`Unsupported name "${w[0]}"`);
    }
    this.fail(`Unexpected "${c}"`);
  }

  parseString() {
    const s = this.s;
    const quote = s[this.pos++];
    const bytes = [];
    while (this.pos < s.length) {
      const c = s[this.pos];
      if (c === quote) { this.pos++; return Buffer.from(bytes).toString('utf8'); }
      if (c === '\\') {
        const n = s[this.pos + 1];
        if (n >= '0' && n <= '9') {
          const m = /\d{1,3}/y;
          m.lastIndex = this.pos + 1;
          const r = m.exec(s);
          bytes.push(Number(r[0]) & 255);
          this.pos = m.lastIndex;
          continue;
        }
        const simple = { n: 10, t: 9, r: 13, a: 7, b: 8, f: 12, v: 11, '\\': 92, '"': 34, "'": 39, '\n': 10 };
        if (n in simple) { bytes.push(simple[n]); this.pos += 2; continue; }
        this.fail(`Unsupported escape \\${n}`);
      }
      bytes.push(...Buffer.from(c, 'utf8'));
      this.pos++;
    }
    this.fail('Unterminated string');
  }

  parseTable() {
    this.pos++; // {
    const arr = [];
    const obj = {};
    let hasKeys = false;
    for (;;) {
      this.skipWs();
      if (this.s[this.pos] === '}') { this.pos++; break; }
      if (this.pos >= this.s.length) this.fail('Table not closed');
      const entryStart = this.pos;
      try {
        let key = null;
        if (this.s[this.pos] === '[') {
          this.pos++;
          key = this.parseValue();
          this.skipWs();
          if (this.s[this.pos] !== ']') this.fail('Expected ]');
          this.pos++;
          this.skipWs();
          if (this.s[this.pos] !== '=') this.fail('Expected =');
          this.pos++;
        } else {
          const id = /[A-Za-z_][A-Za-z0-9_]*/y;
          id.lastIndex = this.pos;
          const m = id.exec(this.s);
          if (m) {
            let q = id.lastIndex;
            while (this.s[q] === ' ' || this.s[q] === '\t') q++;
            if (this.s[q] === '=' && this.s[q + 1] !== '=') {
              key = m[0];
              this.pos = q + 1;
            }
          }
        }
        const value = this.parseValue();
        if (key === null) arr.push(value);
        else { obj[String(key)] = value; hasKeys = true; }
      } catch (e) {
        // Skip to the next comma at this level, or the end of this table.
        this.skipped++;
        this.pos = entryStart;
        this.skipEntry();
        // Always move forward, so a bad entry cannot stop the loop.
        if (this.pos === entryStart) this.pos++;
      }
      this.skipWs();
      if (this.s[this.pos] === ',' || this.s[this.pos] === ';') this.pos++;
    }
    return hasKeys ? { arr, ...obj } : { arr, ...obj };
  }

  // Moves past one entry without parsing it: balances braces, respects strings and comments.
  skipEntry() {
    const s = this.s;
    let depth = 0;
    while (this.pos < s.length) {
      const c = s[this.pos];
      if (c === '"' || c === "'") {
        this.pos++;
        while (this.pos < s.length && s[this.pos] !== c) this.pos += s[this.pos] === '\\' ? 2 : 1;
        this.pos++;
        continue;
      }
      if (c === '{') depth++;
      else if (c === '}') {
        if (depth === 0) return;
        depth--;
      } else if (c === ',' && depth === 0) return;
      this.pos++;
    }
  }
}
