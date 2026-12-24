import { Component, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router, RouterLink } from '@angular/router';
import { filter, map } from 'rxjs';

interface Page {
  id: string;
  title: string;
  text: string[];
  levels?: string;
  /** Short facts under the text. */
  facts?: [string, string][];
  /** The drawing of the map, under the picture about/<id>.webp that every page has. */
  map?: string;
  /** A table of damage numbers, each drawn as in the game. */
  hits?: { kind: string; rule: string; color: string; look: string; sample: string }[];
}

interface Category {
  title: string;
  pages: Page[];
}

/** The documentation. A new page is one entry here and its picture public/about/<id>.webp (server/tools/draw_about_images.py); a new category is one more block. The story is also in architecture/blueprint/story.md. */
const CATEGORIES: Category[] = [
  {
    title: 'Story',
    pages: [
      {
        id: 'story',
        title: 'The Broken Clock',
        text: [
          'In the heart of Atlantis stood a giant bronze clock that controlled time. It broke, the city shattered, and each piece fell into a different century.',
          'The heroes travel from age to age, beat what guards each piece, and rebuild the clock.',
        ],
        map: 'about/water-city-harbour.webp',
      },
      {
        id: 'heroes',
        title: 'The heroes',
        text: [
          'The Medic comes from the future. In her time the broken clock is destroying history, so she travelled back to help. The journey damaged her machines: only her drone still works. With every piece of the clock more of them work again.',
          "The Warrior, the Rifle and the Mage are from Atlantis' own time and learn the weapons of each age.",
        ],
        facts: [
          ['Warrior', 'starts in Land City'],
          ['Medic', 'starts in Land City'],
          ['Rifle', 'starts in Water City'],
          ['Mage', 'starts in Water City'],
        ],
      },
    ],
  },
  {
    title: 'Combat',
    pages: [
      {
        id: 'damage',
        title: 'Damage types',
        text: [
          'Normal damage works against monsters and heroes. It counts after armor and other reductions. It is physical or magic, depending on the hero, and only his main attribute raises it.',
          'Pure damage is for PvP: it only hits heroes and goes through all armor. Every hit on a hero shows two numbers, one normal and one pure. How a hero raises it is not decided yet.',
          'Only normal damage can become Double, True Strike or Fatal. These are chances: every hero starts with 0 % of each and gains them over time from items and the game.',
          'A hit is a range, for example 16,700 to 20,000.',
        ],
        facts: [
          ['Warrior', 'physical damage, raised by strength'],
          ['Rifle', 'physical damage, raised by agility'],
          ['Mage', 'magic damage, raised by energy'],
          ['Medic', 'magic damage, raised by energy'],
        ],
        hits: [
          { kind: 'Normal', rule: 'The base hit', color: '#FFE066', look: 'normal', sample: '1,250' },
          { kind: 'Double', rule: '2 times normal, by chance', color: '#38F2FF', look: 'double', sample: '2,500' },
          { kind: 'True Strike', rule: 'By chance; its effect is not decided yet', color: '#F4F8FF', look: 'strike', sample: '1,250' },
          { kind: 'Fatal', rule: '3 times normal, by chance', color: '#FF3B30', look: 'fatal', sample: '3,750' },
          { kind: 'Poison', rule: 'Small damage over time (planned)', color: '#7CFF3B', look: 'poison', sample: '420' },
          { kind: 'Pure', rule: 'Heroes only, ignores armor (planned)', color: '#E056FD', look: 'pure', sample: '‹1,250›' },
        ],
      },
    ],
  },
  {
    title: 'Maps',
    pages: [
      { id: 'land-city', title: 'Land City', levels: '0–100', text: ['Greek myths: a walled city between forests, a labyrinth and a volcano.'], facts: [['Start of', 'Warrior, Medic'], ['Boss', 'Cetus']], map: 'about/land-city-map.webp' },
      { id: 'water-city', title: 'Water City', levels: '0–100', text: ['Poseidonia, the sunken Greek city, safe under its dome on the sea floor.'], facts: [['Start of', 'Rifle, Mage'], ['Boss', 'Kraken']], map: 'about/water-city-1.webp' },
      { id: 'dungeon', title: 'The Under-Labyrinth', levels: '100–200', text: ['A dungeon of crypts, caves and bronze machines. All heroes meet here.'], facts: [['Boss', 'Bronze giant']], map: 'about/dungeon-map.webp' },
      { id: 'cinder-forum', title: 'Cinder Forum', levels: '200–300', text: ['A Roman city under a burning volcano.'], facts: [['Bosses', 'Beastmaster, Salamander Queen, Forge Master Ignis, Gladiator of Ash'], ['Way in', 'Teleport list, from level 200']], map: 'about/cinder-forum-map.webp' },
      { id: 'ravnsfjord', title: 'Ravnsfjord', levels: '300–400', text: ['The frozen fjords of the Vikings.'], facts: [['Bosses', 'Hel\'s Ferrywoman, The Frost Giant, Jarl Ragnar, Frost Serpent'], ['Way in', 'Teleport list, from level 300']], map: 'about/ravnsfjord-map.webp' },
      { id: 'hinokawa', title: 'Hinokawa', levels: '400–500', text: ['Samurai Japan, when the first guns arrive.'], facts: [['Bosses', 'The Bone Giant, River Dragon, Lady of the Red Moon, The Demon Shogun'], ['Way in', 'Teleport list, from level 400']], map: 'about/hinokawa-map.webp' },
      { id: 'port-mercy', title: 'Port Mercy (Water City 2)', levels: '500–600', text: ['A pirate port that sank into the sea.'], facts: [['Bosses', 'The Customs Judge, Old Barnacle, The Figurehead, Captain Dreadtide'], ['Way in', 'Teleport list, from level 500']], map: 'about/water-city-2.webp' },
      { id: 'meridian', title: 'Meridian', levels: '600–700', text: ['The city of clocks, about 1800. The last piece is here.'], facts: [['Bosses', 'The Puppet Mistress, The Midnight Bell, The Other Hero, The Clockmaker'], ['Way in', 'Teleport list, from level 600']], map: 'about/meridian-map.webp' },
    ],
  },
];

/** Documentation of the game: a tree of categories on the left, the chosen page beside it. The address is /about/:page. */
@Component({
  selector: 'app-about',
  imports: [RouterLink],
  template: `
    <main>
      <nav class="tree" aria-label="Documentation">
        @for (c of categories; track c.title) {
          <details open>
            <summary>{{ c.title }}</summary>
            <ul>
              @for (p of c.pages; track p.id) {
                <li>
                  <a [routerLink]="['/about', p.id]" [class.active]="p === page()" [attr.aria-current]="p === page() ? 'page' : null">
                    {{ p.title }} @if (p.levels) { <small>{{ p.levels }}</small> }
                  </a>
                </li>
              }
            </ul>
          </details>
        }
      </nav>
      <section>
        <img class="scene" [src]="'about/' + page().id + '.webp'" alt="" width="1200" height="600" />
        <h2>{{ page().title }} @if (page().levels; as l) { <span class="tag">Level {{ l }}</span> }</h2>
        @for (t of page().text; track t) { <p>{{ t }}</p> }
        @if (page().facts; as facts) {
          <dl>@for (f of facts; track f[0]) { <dt>{{ f[0] }}</dt><dd>{{ f[1] }}</dd> }</dl>
        }
        @if (page().hits; as hits) {
          <h3>Numbers on the screen</h3>
          <table class="hits">
            <thead><tr><th>Type</th><th>Rule</th><th>Colour</th><th>In the game</th></tr></thead>
            <tbody>
              @for (h of hits; track h.kind) {
                <tr><td>{{ h.kind }}</td><td>{{ h.rule }}</td><td><code>{{ h.color }}</code></td><td class="hit" [class]="h.look" [style.color]="h.color">{{ h.sample }}</td></tr>
              }
            </tbody>
          </table>
        }
        @if (page().map; as src) {
          <figure><img [src]="src" alt="" /><figcaption class="hint">{{ page().levels ? 'Early map drawing. The level numbers on it are old.' : 'The harbour of Water City.' }}</figcaption></figure>
        }
      </section>
    </main>
  `,
  styles: `
    .tree { position: static; display: block; padding: 12px; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); align-self: start; }
    summary { padding: 8px; font-weight: 600; cursor: pointer; }
    ul { margin: 0 0 8px 13px; border-left: 1px solid var(--line); }
    a { display: flex; justify-content: space-between; align-items: center; gap: 8px; min-height: 40px; margin-left: 6px; padding: 4px 10px; border-radius: 8px; color: inherit; text-decoration: none; }
    a:hover { background: var(--bg); }
    a.active { background: var(--bg); color: var(--accent); font-weight: 600; }
    small { white-space: nowrap; }
    p { max-width: 65ch; }
    figure { margin: 20px 0 0; }
    .hits { width: 100%; max-width: 760px; border-collapse: collapse; }
    .hits th, .hits td { padding: 10px; text-align: left; border-bottom: 1px solid var(--line); }
    .hits .hit { background: #2b2a26; font-weight: 700; font-size: 20px; white-space: nowrap; }
    .hits .double { font-size: 26px; font-weight: 900; text-shadow: 0 0 2px #063a4a, 0 0 2px #063a4a; }
    .hits .strike { font-size: 26px; font-weight: 900; text-shadow: 0 0 3px #2a4c78, 0 0 3px #2a4c78; }
    .hits .fatal { font-size: 32px; font-weight: 900; text-shadow: 0 0 2px #ffb703, 0 0 3px #ffb703, 0 0 10px #ffb703; }
    .hits .poison { font-size: 15px; }
    .hits .poison::before { content: ''; display: inline-block; width: 8px; height: 8px; margin-right: 6px; border-radius: 0 50% 50% 50%; background: currentColor; transform: rotate(45deg); }
    .hits .pure { font-size: 25px; font-weight: 900; }
    .scene { width: 100%; margin-bottom: 16px; }
    img { display: block; max-width: 100%; height: auto; border-radius: 10px; }
  `,
})
export class AboutPage {
  private readonly router = inject(Router);
  readonly categories = CATEGORIES;
  private readonly url = toSignal(
    this.router.events.pipe(filter((e) => e instanceof NavigationEnd), map(() => this.router.url)),
    { initialValue: this.router.url },
  );
  /** The page of the address; the first one when it names none. */
  readonly page = computed(() => {
    const id = this.url().split(/[?#]/)[0].split('/')[2];
    const pages = CATEGORIES.flatMap((c) => c.pages);
    return pages.find((p) => p.id === id) ?? pages[0];
  });
}
