// ==== PURE-CORE-START ====
var ARPGWB = (typeof ARPGWB === 'object' && ARPGWB) || {};
(function (NS) {
  'use strict';

  /* ---------------- ARPGWB.Model: constants, defaults, sample data, validation ---------------- */
  var Model = NS.Model = {};
  Model.SCHEMA = 'arpg-design-workbench';
  Model.VERSION = 1;
  Model.STATUSES = ['not researched', 'researched', 'user-edited'];
  Model.FLAGS = ['subjective', 'verified'];
  Model.TARGET_PLATFORMS = ['PC', 'Mobile', 'Cross-Play'];
  Model.ITEM_TYPES = ['Weapon', 'Armor', 'Accessory', 'Consumable', 'Material', 'Currency', 'Cosmetic', 'Other'];

  // The five comparison dimensions. Every reference score and every "my game" value uses the same 0-100 scale.
  Model.DIMENSIONS = [
    { key: 'progression', label: 'Progression Pacing', low: 'Slow burn, long grind', high: 'Fast campaign, frequent resets',
      mine: '0.7 × Campaign-to-Endgame Speed + 0.3 × Auto-Play Ceiling' },
    { key: 'quest', label: 'Quest/Loop Design', low: 'Handcrafted, manual loops', high: 'Automated, repeatable daily loops',
      mine: '0.8 × Auto-Play Ceiling + 0.2 × Campaign-to-Endgame Speed' },
    { key: 'itemization', label: 'Itemization/Sinks', low: 'Safe upgrades, bound gear, light sinks', high: 'Destructive upgrades, open market, heavy sinks',
      mine: '0.6 × Upgrade Risk + 0.4 × Trade Freedom' },
    { key: 'monetization', label: 'Monetization Friction', low: 'Cosmetic only, low friction', high: 'Enriched P2W, high friction',
      mine: '1.0 × Monetization Stance' },
    { key: 'community', label: 'Community Lessons', low: 'Little player backlash or friction', high: 'Heavy backlash or friction reported',
      mine: '0.5 × Monetization Stance + 0.3 × Upgrade Risk + 0.2 × Auto-Play Ceiling' }
  ];
  Model.DIM_KEYS = Model.DIMENSIONS.map(function (d) { return d.key; });

  Model.SLIDERS = [
    { key: 'upgradeRisk', label: 'Upgrade Risk and Destruction', low: 'Safe', high: 'Items can break' },
    { key: 'tradeFreedom', label: 'Trade Freedom', low: 'Bound', high: 'Free Market' },
    { key: 'autoPlay', label: 'Auto-Play/Idle Ceiling', low: 'Manual', high: 'Full Auto' },
    { key: 'monetization', label: 'Monetization Stance', low: 'Cosmetic', high: 'Enriched P2W' },
    { key: 'campaignSpeed', label: 'Campaign-to-Endgame Speed', low: 'Slow Burn', high: 'Fast Reset' },
    { key: 'endgameDepth', label: 'Endgame Content Depth', low: 'Thin', high: 'Deep' }
  ];
  Model.SLIDER_KEYS = Model.SLIDERS.map(function (s) { return s.key; });

  Model.DEFAULT_PARAMS = { platform: 'Mobile', upgradeRisk: 50, tradeFreedom: 50, autoPlay: 30, monetization: 30, campaignSpeed: 50, endgameDepth: 50 };
  // Default weights (documented in the Scoring tab). Monetization counts most because it shapes player trust;
  // Community Lessons and Platform Fit are partly derived from the others, so they count half.
  Model.DEFAULT_WEIGHTS = { progression: 1, quest: 1, itemization: 1, monetization: 1.5, community: 0.5, platform: 0.5 };
  Model.WEIGHT_KEYS = Model.DIM_KEYS.concat(['platform']);

  Model.emptyDimension = function () { return { note: '', score: null, sourceUrl: '', flag: 'subjective' }; };
  Model.emptyDimensions = function () {
    var o = {}; Model.DIM_KEYS.forEach(function (k) { o[k] = Model.emptyDimension(); }); return o;
  };

  Model.slug = function (s) {
    return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'game';
  };
  Model.uniqueId = function (base, existingIds) {
    var id = Model.slug(base), n = 2, set = {};
    (existingIds || []).forEach(function (x) { set[x] = true; });
    var cand = id; while (set[cand]) { cand = id + '-' + n++; }
    return cand;
  };

  Model.makeReference = function (name, link, existingIds, nowIso) {
    return { id: Model.uniqueId(name, existingIds), name: String(name).trim(), link: String(link || '').trim(),
      platforms: [], releaseYear: null, status: 'not researched', sample: false,
      dimensions: Model.emptyDimensions(), lastUpdated: nowIso || null };
  };

  Model.REAL_DATA_LABEL = 'Real data';

  // Researched reference entries (public sources, checked December 2026). Each dimension note says what the source
  // supports and how the 0-100 score was placed. Scores are my placement of the sourced facts on the dimension scale.
  function researchDim(note, score, sourceUrl, flag) { return { note: note, score: score, sourceUrl: sourceUrl, flag: flag }; }
  Model.researchedReferences = function (nowIso) {
    return [
      { id: 'diablo-ii-resurrected', name: 'Diablo II: Resurrected', link: 'https://diablo2.blizzard.com/',
        platforms: ['PC', 'Console'], releaseYear: 2021, status: 'researched', sample: false, lastUpdated: nowIso || null,
        notes: 'Remaster of Diablo II plus Lord of Destruction, released 23 September 2021 on Windows PC, Xbox Series X|S, Xbox One, PS5, PS4 and Nintendo Switch (Blizzard announcement: https://news.blizzard.com/en-us/article/23679610). ' +
          'Mobile: there is no official Diablo II mobile version. Blizzard\'s mobile Diablo is Diablo Immortal (iOS, Android and PC, 2 June 2022: https://www.macrumors.com/2022/06/02/diablo-immortal-ios-now-available/), which is a separate game and already has its own entry. ' +
          'Paid DLC "Reign of the Warlock" (eighth class, Warlock) launched 11 February 2026 at $24.99 (Xbox Wire: https://news.xbox.com/en-us/2026/02/11/the-warlock-comes-to-diablo-ii-resurrected/).',
        dimensions: {
          progression: researchDim('Verified: competitive Ladder seasons began with patch 2.4 (Ladder live 28 April 2022). Players race to level 99; when a season ends, Ladder characters move to non-Ladder and leftover shared-stash items in withdraw-only tabs are later lost. Season length is not stated by Blizzard. Score 40: seasonal resets push it up, but the slow level-99 grind across three difficulties keeps it below the middle (my placement).',
            40, 'https://news.blizzard.com/en-us/article/24261478', 'verified'),
          quest: researchDim('Verified: Terror Zones (patch 2.5, first used in Ladder Season Two, 6 October 2022) move to different zones every hour, raising monster level and loot; players can opt out. The rest of the loop is the original handcrafted 5-act campaign played manually, with no auto-play. Score 25: one rotating repeatable layer on top of a manual, handcrafted loop (my placement).',
            25, 'https://news.blizzard.com/en-us/article/23827590', 'verified'),
          itemization: researchDim('Partly verified: patch 2.4 added Ladder-exclusive runewords and Horadric Cube set-upgrade recipes; Sundering Charms drop only from terrorized elite monsters (Season Two); Reign of the Warlock (2026) adds item stacking, rune/gem/material stash tabs and a loot filter (PC Gamer). Not sourced here: how open trading is and how heavy the item sinks are, so the score is my judgement. Score 45: no destructive upgrades and light sinks, but item value is driven by player trading (my placement).',
            45, 'https://news.blizzard.com/en-gb/article/23788293/diablo-ii-resurrected-patch-2-4-ladder-now-live', 'subjective'),
          monetization: researchDim('Verified: one-time purchase starting at $39.99; TechRadar\'s review (29 Sept 2021) says Blizzard "resisted the urge to add micro-transactions or other real-money systems", calling it "a pure work-for-your-gear endeavor". The only later paid content found is the $24.99 Reign of the Warlock DLC (2026). Score 5: buy-to-play with no in-game shop (my placement).',
            5, 'https://www.techradar.com/reviews/diablo-2-resurrected-review', 'verified'),
          community: researchDim('Verified: weeks of launch outages in October 2021; Blizzard said a singleton legacy service "is struggling to keep up with modern player behavior" and added a login queue. Metacritic PC: critics 80 (46 reviews) vs users 3.3 (2,270 ratings). Lesson: legacy server code and launch load hurt trust in a well-reviewed remaster. Score 50: strong backlash on service quality, not on design or monetization (my placement).',
            50, 'https://us.forums.blizzard.com/en/d2r/t/diablo-ii-resurrected-outages-an-explanation-how-we%E2%80%99ve-been-working-on-it-and-how-we%E2%80%99re-moving-forward/29936', 'verified')
        } },
      { id: 'path-of-exile', name: 'Path of Exile', link: 'https://www.pathofexile.com/',
        platforms: ['PC', 'Console'], releaseYear: 2013, status: 'researched', sample: false, lastUpdated: nowIso || null,
        notes: 'Free-to-play ARPG by Grinding Gear Games. Windows 23 October 2013, Xbox One August 2017, PS4 March 2019, macOS September 2020 (Wikipedia). No mobile version. Metacritic: PC 86, Xbox One 83. ' +
          'Path of Exile 2 is a separate game, in early access since 6 December 2024 on Windows, PS5 and Xbox Series X|S; it is not scored here.',
        dimensions: {
          progression: researchDim('Verified: seasonal Challenge leagues, usually paired with an expansion, run about three months; permanent Standard, Hardcore, SSF and Ruthless leagues also exist. Each league starts a fresh character and economy. Score 65: frequent resets and a fast-moving economy, with a full campaign before the endgame (my placement).',
            65, 'https://en.wikipedia.org/wiki/Path_of_Exile', 'verified'),
          quest: researchDim('Subjective: campaign is handcrafted and played manually; the endgame is a repeatable map loop that changes each league. No auto-play or daily-quest system found. Score 35: repeatable but manual endgame loop (my judgement, not checked against a source in this pass).',
            35, 'https://en.wikipedia.org/wiki/Path_of_Exile', 'subjective'),
          itemization: researchDim('Verified: there is no in-game trading currency; players barter currency items that also reroll item affixes, so they double as sinks. Gold (added in 3.25) cannot be traded. Public trade listing needs a Premium Stash Tab (Maxroll). Score 75: heavy crafting sinks and an open player market (my placement).',
            75, 'https://en.wikipedia.org/wiki/Path_of_Exile', 'verified'),
          monetization: researchDim('Verified: "All microtransaction items are purely cosmetic" and the developer "divorced any game mechanics from the monetization" (Game Developer, 3 March 2014). Friction: stash tabs are sold in the shop (Premium tab 40 points, bundle of 6 for 200) and public trading needs a Premium tab (Maxroll stash guide: https://maxroll.gg/poe/getting-started/stash-tabs-explained). Score 25: cosmetic-first, but convenience sales are close to required for traders (my placement).',
            25, 'https://gamedeveloper.com/business/the-mechanics-and-ethics-of-free-to-play-in-i-path-of-exile-i-', 'verified'),
          community: researchDim('Verified: in 3.19 Lake of Kalandra (August 2022) loot changes were left out of the patch notes; lead developer Chris Wilson\'s "What Happened with Items" post (25 Aug 2022) admitted he did not grasp the impact and promised earlier QA and clearer communication. Lesson: undisclosed loot nerfs cause backlash even when the measured change is small. Score 45: recurring league-launch backlash on loot and balance, little on monetization (my placement).',
            45, 'https://pathofexile.com/forum/view-thread/3300117', 'verified')
        } },
      { id: 'diablo-immortal', name: 'Diablo Immortal', link: 'https://diabloimmortal.blizzard.com/',
        platforms: ['Mobile', 'PC'], releaseYear: 2022, status: 'researched', sample: false, lastUpdated: nowIso || null,
        notes: 'Free-to-play MMO-style ARPG by Blizzard and NetEase, released 2 June 2022 on iOS, Android and PC (open beta) (MacRumors: https://www.macrumors.com/2022/06/02/diablo-immortal-ios-now-available/). ' +
          'Not released in Belgium or the Netherlands because of their loot box laws (PC Gamer: https://www.pcgamer.com/diablo-immortal-wont-be-released-in-belgium-or-the-netherlands-because-of-loot-boxes). ' +
          'Its item catalog in the Items tab is launch-era (six launch classes).',
        dimensions: {
          progression: researchDim('Verified (guide sources, not Blizzard): level cap 60, then Paragon levels with Paragon points. Each server has a Server Paragon Level that starts at 0 and rises daily; players above it earn less XP, players below it earn bonus XP (sources disagree on the exact percentages). Score 60: a time-gated catch-up system rather than seasonal resets (my placement).',
            60, 'https://segmentnext.com/diablo-immortal/mechanics/paragon', 'verified'),
          quest: researchDim('Verified: on mobile, tapping a quest in the Quest Tracker walks the character there automatically (auto-navigation); attacking or using a skill interrupts it, and some steps must be walked by hand. Repeatable daily content includes Bounties, Elder Rifts and the Battle Pass. Score 70: auto-navigation plus a daily-activity loop, but combat stays manual (my placement).',
            70, 'https://gameranx.com/features/id/311132/article/diablo-immortal-how-to-use-auto-navigation/', 'verified'),
          itemization: researchDim('Verified (Blizzard itemization article): legendary items rank up to 20 using salvage materials; ranks 6, 11 and 16 add a Bonus Attribute, and from rank 6 an item can be reforged to reroll its Bonus Attributes. Six primary slots take legendary items with one Legendary Gem socket each; charms reroll with skill stones. Score 70: many parallel upgrade paths and rerolls, with Legendary Gems as the deepest sink (my placement).',
            70, 'https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal', 'verified'),
          monetization: researchDim('Verified: Legendary Gems come mainly from Elder Rifts run with Legendary Crests, which can be bought. A Bellular News estimate put maxing a character\'s gems at about $110,000 (NME, June 2022); later estimates with gem awakening went far higher. The game was withheld from Belgium and the Netherlands over loot box laws. Score 90: paid random rolls on the main power path (my placement).',
            90, 'https://www.nme.com/news/diablo-immortal-criticised-as-maximum-stats-reportedly-cost-87000-3240560', 'verified'),
          community: researchDim('Verified: in June 2022 the PC version reached a Metacritic user score of 0.2, reported as the lowest in the site\'s history, driven by pay-to-win complaints (VGC). Lesson: paid random power on the main progression path brings heavy backlash even when the free campaign is well received. Score 90: the strongest backlash of the three references (my placement).',
            90, 'https://www.videogameschronicle.com/news/diablo-immortal-now-has-the-lowest-user-score-in-metacritic-history', 'verified')
        } }
    ];
  };
  Model.RESEARCHED_IDS = Model.researchedReferences(null).map(function (r) { return r.id; });

  // Topic tabs: sourced facts per reference game. Each entry: { id, title, note, sourceUrl, flag }.
  Model.TOPICS = [
    { key: 'heroes', label: 'Heroes', hint: 'Playable classes, subclasses and how they are unlocked.' },
    { key: 'items', label: 'Item Facts', hint: 'Item tiers, affixes, sockets and special item types.' },
    { key: 'upgrades', label: 'Upgrade System', hint: 'How items are upgraded, crafted or rerolled, and what can go wrong.' },
    { key: 'potions', label: 'Potions', hint: 'Healing and mana consumables, refills and limits.' }
  ];
  Model.TOPIC_KEYS = Model.TOPICS.map(function (t) { return t.key; });
  function fact(id, title, note, sourceUrl, flag) { return { id: id, title: title, note: note, sourceUrl: sourceUrl, flag: flag }; }
  // Facts from public sources found by web search, December 2026. Notes say where a source is old or uncertain.
  Model.researchedTopics = function () {
    return {
      'diablo-ii-resurrected': {
        heroes: [
          fact('d2r-h1', 'Seven base classes', 'Amazon, Assassin, Barbarian, Druid, Necromancer, Paladin and Sorceress. Assassin and Druid came from the Lord of Destruction expansion, which Resurrected includes.', 'https://www.pcgamer.com/diablo-2-build-class-guide', 'verified'),
          fact('d2r-h2', 'Warlock: eighth class, paid DLC', 'Reign of the Warlock DLC launched 11 February 2026 at $24.99 and adds the Warlock class.', 'https://news.xbox.com/en-us/2026/02/11/the-warlock-comes-to-diablo-ii-resurrected/', 'verified')
        ],
        items: [
          fact('d2r-i1', 'Quality tiers', 'From most to least common: low quality, normal, superior, magic, rare, set, unique. Crafted items are a quality of their own and can only be made in the Horadric Cube.', 'https://diablo2.diablowiki.net/Item_quality', 'verified'),
          fact('d2r-i2', 'Rare, set and unique items', 'Rare items have 2 to 6 magic prefixes/suffixes and random names. A full equipped set adds extra bonus properties. Unique items have fixed names and preset properties and are rarer than rare or set items.', 'https://diablo2.diablowiki.net/Item_quality', 'verified'),
          fact('d2r-i3', 'Runewords', 'Plain (non-magic) items with sockets become runewords when the right runes are inserted in the right order. Set items cannot become runewords. Patch 2.4 added Ladder-only runewords.', 'https://www.pcgamer.com/diablo-2-runewords-list-by-level', 'verified'),
          fact('d2r-i4', 'Socket limits', 'Magic items up to 4 sockets, rare up to 2, crafted/set/unique usually 1. Armor tops out at 4 sockets, weapons at 6. Source is a Classic/Lord of Destruction wiki page; not checked for changes in Resurrected.', 'https://diablo2.diablowiki.net/Socket', 'verified')
        ],
        upgrades: [
          fact('d2r-u1', 'Horadric Cube recipes', 'Upgrades and crafting go through fixed Cube recipes: crafted items, socketing, rune and gem upgrades, rerolls. Inputs are consumed; the recipe result is fixed.', 'https://maxroll.gg/d2/resources/horadric-cube-recipes', 'verified'),
          fact('d2r-u2', 'Rune upgrades', 'Three of the same rune make the next rune up to Thul; after that a gem is also needed, and from Um on two runes plus a gem (flawless gems near the top, for example 2 Lo + Flawless Topaz = Sur).', 'https://www.windowscentral.com/diablo-2-resurrected-horadric-cube-recipes', 'verified'),
          fact('d2r-u3', 'Set item upgrade recipes (2.4)', 'Patch 2.4 added Horadric Cube recipes that upgrade set items.', 'https://news.blizzard.com/en-gb/article/23788293/diablo-ii-resurrected-patch-2-4-ladder-now-live', 'verified'),
          fact('d2r-u4', 'No break-on-failure', 'No recipe found in these sources destroys the target item on a failed upgrade; upgrades are deterministic recipes. My reading of the sources, not a stated rule.', '', 'subjective')
        ],
        potions: [
          fact('d2r-p1', 'Five sizes of healing and mana potions', 'Minor, Light, (normal), Greater and Super. Larger potions restore more.', 'https://diablo2.diablowiki.net/Potions', 'verified'),
          fact('d2r-p2', 'Amount depends on class', 'Healing and mana potions restore different amounts per class (a Barbarian gets more healing from the same potion than a Sorceress). Mana potions restore faster than healing potions.', 'https://diablo2.wiki.fextralife.com/Potions', 'verified'),
          fact('d2r-p3', 'Rejuvenation potions', 'Rejuvenation restores 35% of life and mana instantly; Full Rejuvenation restores 100%. Cube recipe: 3 healing + 3 mana potions + 1 chipped gem = Rejuvenation Potion.', 'https://diablo2.wiki.fextralife.com/Rejuvenation+Potion', 'verified'),
          fact('d2r-p4', 'Belt slots', 'Healing, mana and rejuvenation potions go into the belt automatically when a belt column is free; the belt type sets how many fit.', 'https://diablo2.diablowiki.net/Potion', 'verified')
        ]
      },
      'path-of-exile': {
        heroes: [
          fact('poe-h1', 'Seven core classes', 'Marauder, Duelist, Ranger, Shadow, Witch, Templar and Scion, placed on the passive tree by the three attributes Strength, Dexterity and Intelligence.', 'https://dotesports.com/path-of-exile/news/all-path-of-exile-classes-all-poe-core-and-ascendancy-subclasses', 'verified'),
          fact('poe-h2', 'Ascendancy subclasses', 'Each class picks one of three Ascendancy subclasses; Scion has only one (Ascendant), 19 in all. A late-2026 source reports a new Scion Ascendancy (Luminary, patch 3.29); not confirmed against official notes.', 'https://www.poewiki.net/wiki/Ascendancy', 'verified')
        ],
        items: [
          fact('poe-i1', 'Rarity tiers', 'Normal, Magic (1 or 2 mods), Rare (up to 6 mods) and Unique.', 'https://www.poewiki.net/wiki/Rare', 'verified'),
          fact('poe-i2', 'Sockets and links', 'Socket count depends on item level, not rarity. Links between sockets are random (same rules as an Orb of Fusing). Source is old (2013 era); check for later changes.', 'https://pathofexile.fandom.com/wiki/Rarity', 'verified'),
          fact('poe-i3', 'Currency items instead of gold', 'There is no gold-based trading currency: players barter currency items that also modify items. Gold (3.25) cannot be traded. Prices are quoted in Chaos Orbs.', 'https://en.wikipedia.org/wiki/Path_of_Exile', 'verified')
        ],
        upgrades: [
          fact('poe-u1', 'Rarity upgrades with orbs', 'Orb of Transmutation: normal to magic. Orb of Alchemy: normal to rare. Regal Orb: magic to rare.', 'https://www.poewiki.net/wiki/Rare', 'verified'),
          fact('poe-u2', 'Rerolling and adding mods', 'Chaos Orb rerolls a rare item with new random affixes; Exalted Orb adds an affix to a rare item with an open slot. Every use consumes the orb, so crafting is a currency sink.', 'https://www.poewiki.net/wiki/Currency', 'verified'),
          fact('poe-u3', 'Corruption (risk)', 'Vaal Orb corrupts an item for a chance at a corrupted modifier; a corrupted item can afterwards only be modified with Tainted currency. This is the main "risky" upgrade.', 'https://www.sportskeeda.com/mmo/poe-crafting-currencies-orbs', 'verified')
        ],
        potions: [
          fact('poe-p1', 'Flasks instead of potions', 'Reusable flasks: recovery flasks (life, mana or both) and utility flasks (temporary bonus). Recovery stops once life or mana is full.', 'https://pathofexile.fandom.com/wiki/Mana_Flask', 'verified'),
          fact('poe-p2', 'Charges refill from kills', 'Flasks store charges that refill mainly by killing monsters, and fully in town. Some ascendancies and unique items add other refill routes.', 'https://maxroll.gg/poe/getting-started/flasks-for-beginners', 'verified'),
          fact('poe-p3', 'Flask quality', 'Quality on recovery flasks raises the amount recovered; on utility flasks it raises the duration.', 'https://pathofexile.fandom.com/wiki/Mana_Flask', 'verified')
        ]
      },
      'diablo-immortal': {
        heroes: [
          fact('di-h1', 'Six launch classes', 'Barbarian, Crusader, Demon Hunter, Monk, Necromancer and Wizard, each with its own class-only legendary weapons and armor. Classes added after launch are not covered by this data.', 'https://diabloimmortal.wiki.fextralife.com/Barbarian_Weapons', 'verified'),
          fact('di-h2', 'Level 60, then Paragon', 'Character level caps at 60; after that XP gives Paragon levels and points, held back by a Server Paragon Level that rises daily. Guide source; exact XP percentages differ between guides.', 'https://segmentnext.com/diablo-immortal/mechanics/paragon', 'verified')
        ],
        items: [
          fact('di-i1', 'Twelve gear slots', 'Primary slots (head, torso, shoulders, legs, weapon, off-hand) hold legendary items with skill-changing effects; secondary slots (neck, waist, two rings, feet, hands) add stats and magic attributes.', 'https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal', 'verified'),
          fact('di-i2', 'Quality tiers', 'Normal (white), magic (blue), rare (yellow) and legendary (orange). Every legendary item is class-specific and changes a class skill.', 'https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal', 'verified'),
          fact('di-i3', 'Sets on secondary slots', 'The pre-launch article said there would be no set items, but at launch eight six-piece sets exist on the secondary slots (rings, amulet and so on), with 2-, 4- and 6-piece bonuses, dropping in Hell difficulty dungeons.', 'https://diabloimmortal.wiki.fextralife.com/Set_Items', 'verified'),
          fact('di-i4', 'Sockets', 'Each primary slot has one socket that takes only a Legendary Gem; secondary slots take common gems (neck 3, hands 3, waist 3, feet 3, each ring 1).', 'https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal', 'verified')
        ],
        upgrades: [
          fact('di-u1', 'Item ranks and reforging', 'Legendary items rank up to 20 with salvage materials. Ranks 6, 11 and 16 add a Bonus Attribute; from rank 6 an item can be reforged to reroll those attributes.', 'https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal', 'verified'),
          fact('di-u2', 'Gem combining', 'Common gems have up to ten ranks; three gems of one rank combine into one of the next rank at a town artisan.', 'https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal', 'verified'),
          fact('di-u3', 'Legendary Gems from crests (paid risk)', 'Legendary Gems come mainly from Elder Rifts run with Legendary Crests, which can be bought; 1- to 5-star gems are random. Guides report a guaranteed 5-star gem on the 50th crest.', 'https://gamerant.com/diablo-immortal-microtransaction-controversy-legendary-gems-pay-win-expensive/', 'verified'),
          fact('di-u4', 'Charm rerolls', 'Charms roll one to five skill rank bonuses; unwanted charms break into skill stones, which reroll other charms.', 'https://news.blizzard.com/en-us/article/23574266/itemization-in-diablo-immortal', 'verified')
        ],
        potions: [
          fact('di-p1', 'One healing potion with a cooldown', 'The healing potion has a cooldown and refills its charges over time and in combat; health orbs dropped by enemies heal without a cooldown. Guide source, launch era.', 'https://twinfinite.net/guides/diablo-immortal-heal-health-how/', 'verified')
        ]
      }
    };
  };
  Model.emptyTopics = function () { var o = {}; Model.TOPIC_KEYS.forEach(function (k) { o[k] = []; }); return o; };
  // Researched entries carry their topic facts.
  var researchedBase = Model.researchedReferences;
  Model.researchedReferences = function (nowIso) {
    var t = Model.researchedTopics();
    return researchedBase(nowIso).map(function (r) { r.topics = t[r.id] || Model.emptyTopics(); return r; });
  };
  // Each researched entry is added once, also to states saved before it existed; deleting it later sticks.
  Model.seedResearched = function (refs, seeded, nowIso) {
    seeded = Array.isArray(seeded) ? seeded : [];
    var have = {}, done = {}; refs.forEach(function (r) { have[r.id] = true; }); seeded.forEach(function (id) { done[id] = true; });
    return { references: refs.concat(Model.researchedReferences(nowIso).filter(function (r) { return !have[r.id] && !done[r.id]; })),
      seeded: Model.RESEARCHED_IDS.slice().concat(seeded.filter(function (id) { return Model.RESEARCHED_IDS.indexOf(id) < 0; })) };
  };
  // Dummy data (the old placeholder games, flagged sample: true) is never kept.
  Model.dropSamples = function (refs) { return (refs || []).filter(function (r) { return !(r && r.sample === true); }); };

  Model.defaultMyGame = function () {
    var p = {}; Object.keys(Model.DEFAULT_PARAMS).forEach(function (k) { p[k] = Model.DEFAULT_PARAMS[k]; });
    return { name: 'My ARPG', pitch: '', config: p, items: [], plans: [], strategies: [], notes: [] };
  };
  Model.defaultWeights = function () {
    var w = {}; Model.WEIGHT_KEYS.forEach(function (k) { w[k] = Model.DEFAULT_WEIGHTS[k]; }); return w;
  };
  Model.defaultState = function (nowIso) {
    return { schema: Model.SCHEMA, version: Model.VERSION, references: Model.researchedReferences(nowIso),
      myGame: Model.defaultMyGame(), weights: Model.defaultWeights(), selectedRefs: [], ideas: '', promptCategory: 'Items',
      seededResearch: Model.RESEARCHED_IDS.slice(), seededTopics: true };
  };

  function isObj(x) { return x !== null && typeof x === 'object' && !Array.isArray(x); }
  function isUrlOrEmpty(s) { return typeof s === 'string' && (s === '' || /^https?:\/\/\S+$/i.test(s)); }
  Model.isUrlOrEmpty = isUrlOrEmpty;
  function isScore(x) { return x === null || (typeof x === 'number' && isFinite(x) && x >= 0 && x <= 100); }
  Model.isScore = isScore;

  Model.validateReference = function (r, path, errors) {
    if (!isObj(r)) { errors.push(path + ': must be an object'); return; }
    if (typeof r.id !== 'string' || !r.id.trim()) errors.push(path + '.id: must be a non-empty string');
    if (typeof r.name !== 'string' || !r.name.trim()) errors.push(path + '.name: must be a non-empty string');
    if (!isUrlOrEmpty(r.link)) errors.push(path + '.link: must be an http(s) URL or ""');
    if (!Array.isArray(r.platforms) || r.platforms.some(function (p) { return typeof p !== 'string'; }))
      errors.push(path + '.platforms: must be an array of strings');
    if (!(r.releaseYear === null || (Number.isInteger(r.releaseYear) && r.releaseYear >= 1970 && r.releaseYear <= 2100)))
      errors.push(path + '.releaseYear: must be null or a whole year between 1970 and 2100');
    if (r.notes !== undefined && typeof r.notes !== 'string') errors.push(path + '.notes: must be a string if present');
    if (Model.STATUSES.indexOf(r.status) < 0) errors.push(path + '.status: must be one of ' + Model.STATUSES.join(' | '));
    if (r.lastUpdated !== null && (typeof r.lastUpdated !== 'string' || isNaN(Date.parse(r.lastUpdated))))
      errors.push(path + '.lastUpdated: must be null or an ISO date string');
    if (!isObj(r.dimensions)) { errors.push(path + '.dimensions: must be an object with ' + Model.DIM_KEYS.join(', ')); return; }
    Model.DIM_KEYS.forEach(function (k) {
      var d = r.dimensions[k], p = path + '.dimensions.' + k;
      if (!isObj(d)) { errors.push(p + ': missing or not an object'); return; }
      if (typeof d.note !== 'string') errors.push(p + '.note: must be a string');
      if (!isScore(d.score)) errors.push(p + '.score: must be null or a number from 0 to 100');
      if (!isUrlOrEmpty(d.sourceUrl)) errors.push(p + '.sourceUrl: must be an http(s) URL or ""');
      if (Model.FLAGS.indexOf(d.flag) < 0) errors.push(p + '.flag: must be "subjective" or "verified"');
    });
    if (r.topics !== undefined) {
      if (!isObj(r.topics)) { errors.push(path + '.topics: must be an object'); return; }
      Model.TOPIC_KEYS.forEach(function (k) {
        var list = r.topics[k], tp = path + '.topics.' + k;
        if (list === undefined) return;
        if (!Array.isArray(list)) { errors.push(tp + ': must be an array'); return; }
        list.forEach(function (f, i) {
          var fp = tp + '[' + i + ']';
          if (!isObj(f) || typeof f.title !== 'string' || typeof f.note !== 'string') errors.push(fp + ': needs string title and note');
          else {
            if (!isUrlOrEmpty(f.sourceUrl)) errors.push(fp + '.sourceUrl: must be an http(s) URL or ""');
            if (Model.FLAGS.indexOf(f.flag) < 0) errors.push(fp + '.flag: must be "subjective" or "verified"');
          }
        });
      });
    }
  };

  Model.validateMyGame = function (g, errors) {
    if (!isObj(g)) { errors.push('myGame: must be an object'); return; }
    if (typeof g.name !== 'string') errors.push('myGame.name: must be a string');
    if (!isObj(g.config)) errors.push('myGame.config: must be an object');
    else {
      if (Model.TARGET_PLATFORMS.indexOf(g.config.platform) < 0) errors.push('myGame.config.platform: must be one of ' + Model.TARGET_PLATFORMS.join(' | '));
      Model.SLIDER_KEYS.forEach(function (k) {
        if (!(typeof g.config[k] === 'number' && g.config[k] >= 0 && g.config[k] <= 100)) errors.push('myGame.config.' + k + ': must be a number from 0 to 100');
      });
    }
    if (!Array.isArray(g.items)) errors.push('myGame.items: must be an array');
    else g.items.forEach(function (it, i) {
      if (!isObj(it) || typeof it.name !== 'string' || typeof it.type !== 'string') errors.push('myGame.items[' + i + ']: needs string name and type');
    });
    ['plans', 'strategies', 'notes'].forEach(function (k) {
      if (!Array.isArray(g[k])) errors.push('myGame.' + k + ': must be an array');
      else g[k].forEach(function (n, i) {
        if (!isObj(n) || typeof n.title !== 'string' || typeof n.body !== 'string') errors.push('myGame.' + k + '[' + i + ']: needs string title and body');
      });
    });
  };

  // Validates an imported/exported workspace. Returns { ok, errors }.
  Model.validateState = function (obj) {
    var errors = [];
    if (!isObj(obj)) return { ok: false, errors: ['File must contain a JSON object at the top level'] };
    if (obj.schema !== Model.SCHEMA) errors.push('schema: expected "' + Model.SCHEMA + '"');
    if (obj.version !== Model.VERSION) errors.push('version: expected ' + Model.VERSION);
    if (!Array.isArray(obj.references)) errors.push('references: must be an array');
    else {
      var seen = {};
      obj.references.forEach(function (r, i) {
        Model.validateReference(r, 'references[' + i + ']', errors);
        if (isObj(r) && typeof r.id === 'string') {
          if (seen[r.id]) errors.push('references[' + i + '].id: duplicate id "' + r.id + '"');
          seen[r.id] = true;
        }
      });
    }
    if (obj.myGame !== undefined) Model.validateMyGame(obj.myGame, errors);
    if (obj.weights !== undefined) {
      if (!isObj(obj.weights)) errors.push('weights: must be an object');
      else Model.WEIGHT_KEYS.forEach(function (k) {
        var w = obj.weights[k];
        if (!(typeof w === 'number' && w >= 0 && w <= 5)) errors.push('weights.' + k + ': must be a number from 0 to 5');
      });
    }
    if (obj.selectedRefs !== undefined && (!Array.isArray(obj.selectedRefs) || obj.selectedRefs.some(function (s) { return typeof s !== 'string'; })))
      errors.push('selectedRefs: must be an array of strings');
    if (obj.ideas !== undefined && typeof obj.ideas !== 'string') errors.push('ideas: must be a string');
    return { ok: errors.length === 0, errors: errors };
  };

  // Parse + validate text from a file. Never throws.
  Model.parseImport = function (text) {
    var obj;
    try { obj = JSON.parse(text); }
    catch (e) { return { ok: false, errors: ['Not valid JSON: ' + e.message] }; }
    var v = Model.validateState(obj);
    return v.ok ? { ok: true, errors: [], value: obj } : v;
  };

  /* ---------------- ARPGWB.Scoring: pure similarity math ---------------- */
  var Scoring = NS.Scoring = {};
  function clamp(x) { return Math.max(0, Math.min(100, x)); }
  function r1(x) { return Math.round(x * 10) / 10; }
  Scoring.COEFFICIENTS = {
    progression: { campaignSpeed: 0.7, autoPlay: 0.3 },
    quest: { autoPlay: 0.8, campaignSpeed: 0.2 },
    itemization: { upgradeRisk: 0.6, tradeFreedom: 0.4 },
    monetization: { monetization: 1.0 },
    community: { monetization: 0.5, upgradeRisk: 0.3, autoPlay: 0.2 }
  };
  Scoring.SIMILARITY_FORMULA = 'dimension similarity = 100 − |mine − reference|;  match score = Σ(weight × similarity) ÷ Σ(weight), over dimensions where the reference has a score and the weight is above 0';
  Scoring.PLATFORM_FORMULA = 'Platform Fit: PC or Mobile target = 100 if the reference lists it, else 0. Cross-Play target = 100 if the reference lists both PC and Mobile, 50 if one, 0 if neither.';

  // Map my slider configuration onto the 0-100 dimension scale.
  Scoring.profileFromParams = function (p) {
    var out = {};
    Object.keys(Scoring.COEFFICIENTS).forEach(function (dim) {
      var c = Scoring.COEFFICIENTS[dim], s = 0;
      Object.keys(c).forEach(function (k) { s += c[k] * (Number(p[k]) || 0); });
      out[dim] = r1(clamp(s));
    });
    return out;
  };

  Scoring.platformFit = function (target, platforms) {
    var list = (platforms || []).map(function (x) { return String(x).toLowerCase(); });
    var pc = list.indexOf('pc') >= 0, mob = list.indexOf('mobile') >= 0;
    if (target === 'PC') return pc ? 100 : 0;
    if (target === 'Mobile') return mob ? 100 : 0;
    if (target === 'Cross-Play') return pc && mob ? 100 : (pc || mob ? 50 : 0);
    return null;
  };

  function describeGap(mine, ref, dim) {
    var diff = mine - ref;
    if (Math.abs(diff) < 5) return 'nearly identical';
    var dir = diff > 0 ? 'more toward "' + dim.high + '"' : 'more toward "' + dim.low + '"';
    return 'yours is ' + Math.abs(r1(diff)) + ' points ' + dir;
  }

  // Similarity of my configuration to one reference. Pure.
  Scoring.similarity = function (params, ref, weights) {
    var profile = Scoring.profileFromParams(params), parts = [], wSum = 0, acc = 0, scored = 0;
    Model.DIMENSIONS.forEach(function (dim) {
      var refScore = ref.dimensions && ref.dimensions[dim.key] ? ref.dimensions[dim.key].score : null;
      var w = Number(weights[dim.key]) || 0, mine = profile[dim.key];
      var part = { key: dim.key, label: dim.label, mine: mine, ref: refScore, weight: w, sim: null, contribution: 0, explanation: '' };
      if (refScore === null || refScore === undefined) part.explanation = 'No reference score yet, skipped';
      else {
        scored++;
        part.sim = r1(100 - Math.abs(mine - refScore));
        part.explanation = 'Yours ' + mine + ' vs ' + refScore + ': ' + part.sim + '% alike, ' + describeGap(mine, refScore, dim) +
          (w === 0 ? ' (weight 0, ignored)' : '');
        if (w > 0) { wSum += w; acc += w * part.sim; }
      }
      parts.push(part);
    });
    var pw = Number(weights.platform) || 0, fit = Scoring.platformFit(params.platform, ref.platforms);
    var hasPlatforms = Array.isArray(ref.platforms) && ref.platforms.length > 0;
    var pPart = { key: 'platform', label: 'Platform Fit', mine: params.platform, ref: hasPlatforms ? ref.platforms.join(', ') : null,
      weight: pw, sim: hasPlatforms ? fit : null, contribution: 0, explanation: '' };
    if (!hasPlatforms) pPart.explanation = 'Reference has no platforms listed, skipped';
    else {
      pPart.explanation = 'Target ' + params.platform + ' vs ' + ref.platforms.join('/') + ': fit ' + fit + (pw === 0 ? ' (weight 0, ignored)' : '');
      if (pw > 0 && scored > 0) { wSum += pw; acc += pw * fit; }
    }
    parts.push(pPart);
    var score = wSum > 0 && scored > 0 ? r1(acc / wSum) : null;
    parts.forEach(function (p) { if (p.sim !== null && wSum > 0 && p.weight > 0 && score !== null) p.contribution = r1(p.weight * p.sim / wSum); });
    return { refId: ref.id, name: ref.name, status: ref.status, score: score, scoredDimensions: scored, coverage: scored + '/' + Model.DIM_KEYS.length, parts: parts };
  };

  // Rank all references, best first. Unscored references go last (score null).
  Scoring.rank = function (params, refs, weights) {
    return (refs || []).map(function (r) { return Scoring.similarity(params, r, weights); })
      .sort(function (a, b) {
        if (a.score === null && b.score === null) return a.name.localeCompare(b.name);
        if (a.score === null) return 1;
        if (b.score === null) return -1;
        return b.score - a.score || a.name.localeCompare(b.name);
      });
  };
  Scoring.topMatches = function (params, refs, weights, n) {
    return Scoring.rank(params, refs, weights).filter(function (m) { return m.score !== null; }).slice(0, n || 2);
  };

  /* ---------------- ARPGWB.Conflicts: rule-based detection, pure ---------------- */
  var Conflicts = NS.Conflicts = {};
  Conflicts.SEVERITY_ORDER = { High: 3, Medium: 2, Low: 1 };
  Conflicts.RULES = [
    { id: 'free-trade-full-auto', title: 'Free trading with full automation',
      inputs: ['tradeFreedom', 'autoPlay'], conditionText: 'Trade Freedom ≥ 70 AND Auto-Play/Idle Ceiling ≥ 70', severity: 'High',
      condition: function (p) { return p.tradeFreedom >= 70 && p.autoPlay >= 70; },
      explanation: 'When characters can farm unattended and everything they farm can be sold, bot and multi-account farms flood the market. Prices collapse, real players lose the value of their drops, and real-money trading grows.',
      solutions: ['Bind the most valuable drops (on pickup or on equip) and keep free trade for materials only.',
        'Cut or remove loot from auto-play time (diminishing returns after N hours, auto-play earns only EXP).',
        'Add trade friction: listing fees, trade cooldowns, or a level/playtime gate before trading.'] },
    { id: 'destruction-aggressive-monetization', title: 'High upgrade destruction with aggressive monetization',
      inputs: ['upgradeRisk', 'monetization'], conditionText: 'Upgrade Risk ≥ 70 AND Monetization Stance ≥ 70', severity: 'High',
      condition: function (p) { return p.upgradeRisk >= 70 && p.monetization >= 70; },
      explanation: 'Gear that can break on upgrade, combined with paid protection or paid retries, reads to players as a paid gamble. It concentrates spending in a few players, drives away everyone else, and can draw loot-box style regulation.',
      solutions: ['Make failure protection earnable in play, not only purchasable.',
        'Replace destruction with downgrade-by-one or a pity counter that guarantees success after N failures.',
        'Keep monetization on convenience and cosmetics for the upgrade system specifically.'] },
    { id: 'fast-progression-thin-endgame', title: 'Fast progression with limited endgame content',
      inputs: ['campaignSpeed', 'endgameDepth'], conditionText: 'Campaign-to-Endgame Speed ≥ 70 AND Endgame Content Depth ≤ 35', severity: 'Medium',
      condition: function (p) { return p.campaignSpeed >= 70 && p.endgameDepth <= 35; },
      explanation: 'Players reach the end of the campaign quickly and then find little to do. Retention drops right after the campaign and the content team cannot keep up.',
      solutions: ['Slow the campaign (longer level curve, gated zones) until the endgame is ready.',
        'Add repeatable endgame systems before launch: scaling dungeons, seasonal ladders, world bosses.',
        'Use seasonal resets so a fast campaign becomes a feature rather than a gap.'] }
  ];

  function stripRule(r, kind) {
    return { id: r.id, kind: kind, title: r.title, inputs: r.inputs.slice(), conditionText: r.conditionText, severity: r.severity,
      explanation: r.explanation, solutions: r.solutions.slice() };
  }
  // Returns fired conflict rules (real conflicts), most severe first.
  Conflicts.evaluate = function (params, rules) {
    return (rules || Conflicts.RULES).filter(function (r) { return !!r.condition(params); })
      .map(function (r) { return stripRule(r, 'conflict'); })
      .sort(function (a, b) { return Conflicts.SEVERITY_ORDER[b.severity] - Conflicts.SEVERITY_ORDER[a.severity]; });
  };

  // General recommendations: guidance, not rule-based conflicts. ctx = { ranking }.
  Conflicts.RECOMMENDATIONS = [
    { id: 'rec-mobile-manual', title: 'Mobile with almost no auto-play', inputs: ['platform', 'autoPlay'], severity: 'Low',
      conditionText: 'Target Platform = Mobile AND Auto-Play/Idle Ceiling < 25',
      condition: function (p) { return p.platform === 'Mobile' && p.autoPlay < 25; },
      explanation: 'Mobile sessions are short and often one-handed. A fully manual loop can feel like a chore on a phone.',
      solutions: ['Offer auto-pathing or auto-quest for travel and easy content, keep bosses and PvP manual.'] },
    { id: 'rec-pc-full-auto', title: 'PC with heavy auto-play', inputs: ['platform', 'autoPlay'], severity: 'Low',
      conditionText: 'Target Platform = PC AND Auto-Play/Idle Ceiling ≥ 80',
      condition: function (p) { return p.platform === 'PC' && p.autoPlay >= 80; },
      explanation: 'PC action-RPG players often expect hands-on combat; heavy automation can read as "the game plays itself".',
      solutions: ['Limit automation to travel and low-tier farming.'] },
    { id: 'rec-crossplay-p2w', title: 'Cross-play with strong monetization', inputs: ['platform', 'monetization'], severity: 'Low',
      conditionText: 'Target Platform = Cross-Play AND Monetization Stance ≥ 60',
      condition: function (p) { return p.platform === 'Cross-Play' && p.monetization >= 60; },
      explanation: 'Store rules and pricing differ between PC and mobile stores; one shared economy has to work under both.',
      solutions: ['Plan price parity and store-policy checks per platform early.'] },
    { id: 'rec-bound-destruction', title: 'Destructive upgrades with bound gear', inputs: ['upgradeRisk', 'tradeFreedom'], severity: 'Low',
      conditionText: 'Upgrade Risk ≥ 60 AND Trade Freedom ≤ 25',
      condition: function (p) { return p.upgradeRisk >= 60 && p.tradeFreedom <= 25; },
      explanation: 'If gear breaks and cannot be bought back from other players, each failure sets a player far back.',
      solutions: ['Add a salvage or partial refund on failure.'] },
    { id: 'rec-closest-backlash', title: 'Closest reference had heavy community friction', inputs: ['closest reference'], severity: 'Low',
      conditionText: 'Closest reference Community Lessons score ≥ 75',
      condition: function (p, ctx) {
        var top = ctx && ctx.ranking && ctx.ranking[0];
        if (!top || top.score === null) return false;
        var c = top.parts.filter(function (x) { return x.key === 'community'; })[0];
        return !!c && c.ref !== null && c.ref >= 75;
      },
      explanation: 'Your design sits closest to a game whose community friction score is high. Review what players objected to before copying its systems.',
      solutions: ['Fill in that reference\'s Community Lessons note and list the specific complaints.'] },
    { id: 'rec-thin-reference-data', title: 'Too little reference data', inputs: ['reference scores'], severity: 'Low',
      conditionText: 'Fewer than 2 references have any dimension score',
      condition: function (p, ctx) {
        var r = (ctx && ctx.ranking) || []; return r.filter(function (m) { return m.score !== null; }).length < 2;
      },
      explanation: 'Similarity needs scored references. With fewer than two, the top-2 comparison is not meaningful.',
      solutions: ['Add scores to reference games in the Reference Games tab.'] }
  ];
  Conflicts.recommend = function (params, ctx) {
    return Conflicts.RECOMMENDATIONS.filter(function (r) { return !!r.condition(params, ctx); })
      .map(function (r) { return stripRule(r, 'recommendation'); });
  };
  // Top N design risks: real conflicts first (by severity), then recommendations.
  Conflicts.topRisks = function (params, ctx, n) {
    return Conflicts.evaluate(params).concat(Conflicts.recommend(params, ctx)).slice(0, n || 2);
  };

  /* ---------------- ARPGWB.Prompt: AI prompt + fixed JSON schema, pure ---------------- */
  var Prompt = NS.Prompt = {};
  Prompt.CATEGORIES = ['Items', 'Quests', 'Economy', 'Crafting', 'Progression', 'PvP', 'Monetization', 'Anti-Cheat'];
  Prompt.SCHEMA_ID = 'arpg-workbench.prompt/v1';
  Prompt.SCHEMA_DOC = {
    schema: 'string, always "' + Prompt.SCHEMA_ID + '"',
    category: 'string, one of ' + Prompt.CATEGORIES.join(' | '),
    generatedAt: 'string, ISO 8601 timestamp',
    myGame: { name: 'string', targetPlatform: 'string, PC | Mobile | Cross-Play',
      sliders: { upgradeRisk: 'number 0-100', tradeFreedom: 'number 0-100', autoPlay: 'number 0-100', monetization: 'number 0-100', campaignSpeed: 'number 0-100', endgameDepth: 'number 0-100' },
      dimensionProfile: { progression: 'number 0-100', quest: 'number 0-100', itemization: 'number 0-100', monetization: 'number 0-100', community: 'number 0-100' } },
    weights: { progression: 'number', quest: 'number', itemization: 'number', monetization: 'number', community: 'number', platform: 'number' },
    referenceScores: '[ { id: string, name: string, status: string, matchScore: number 0-100 | null, coverage: string "n/5" } ] (all references, best first)',
    selectedReferences: '[ { id: string, name: string, status: string, platforms: string[], releaseYear: number | null, dimensions: { <dimension>: number 0-100 | null } } ]',
    conflicts: '[ { id: string, severity: "Low" | "Medium" | "High", title: string, explanation: string, solutions: string[] } ] (rule-based conflicts only)',
    itemExamples: '[ { game: string, kind: string (Base | Unique | Set | Runeword | Legendary | Legendary Gem), name: string, base: string (base item or allowed items), category: string, tier: string, damage: string, defense: string, speed: string, requirements: string, other: string } ] (real base items from the selected reference games, spread over categories and levels)'
  };
  Prompt.DEFAULT_EXAMPLES = 40;

  // Real base items from the catalog, spread evenly over categories and levels, for the AI to use as stat-range examples.
  Prompt.itemExamples = function (catalog, refs, perGame) {
    var out = [], n = Math.max(0, Math.floor(Number(perGame) || 0));
    if (!catalog || !n) return out;
    (refs || []).forEach(function (r) {
      var c = catalog[r.id]; if (!c || !Array.isArray(c.items) || !c.items.length) return;
      var byCat = {}, cats = [];
      c.items.forEach(function (it) { var key = (it.k || 'Base') + ' / ' + it.c; if (!byCat[key]) { byCat[key] = []; cats.push(key); } byCat[key].push(it); });
      var k = Math.max(1, Math.ceil(n / cats.length)), lanes = cats.map(function (cat) {
        var list = byCat[cat].slice().sort(function (a, b) { return (a.lvl || 0) - (b.lvl || 0); }), pick = [], used = {};
        for (var i = 0; i < Math.min(k, list.length); i++) {
          var idx = k === 1 ? Math.floor((list.length - 1) / 2) : Math.round(i * (list.length - 1) / (k - 1));
          if (!used[idx]) { used[idx] = true; pick.push(list[idx]); }
        }
        return pick;
      });
      // Interleave lanes by item type (Base, Unique, Set, Runeword…) so small budgets still cover every type.
      var byKind = {}, kindOrder = [];
      lanes.forEach(function (lane, li) { var kd = cats[li].split(' / ')[0]; if (!byKind[kd]) { byKind[kd] = []; kindOrder.push(kd); } byKind[kd].push(lane); });
      var mixed = [];
      for (var j = 0; mixed.length < lanes.length; j++) kindOrder.forEach(function (kd) { if (byKind[kd][j]) mixed.push(byKind[kd][j]); });
      lanes = mixed;
      var taken = 0;
      for (var round = 0; taken < n; round++) {
        var any = false;
        lanes.forEach(function (lane) {
          if (taken < n && lane[round]) {
            var it = lane[round]; any = true; taken++;
            out.push({ game: r.name, kind: it.k || 'Base', name: it.n, base: it.b || '', category: it.c, tier: it.t || '', damage: it.dmg || '', defense: it.def || '',
              speed: it.spd || '', requirements: it.req || '', other: it.o || '' });
          }
        });
        if (!any) break;
      }
    });
    return out;
  };

  Prompt.buildPayload = function (state, category, nowIso, catalog) {
    var cfg = state.myGame.config, ranking = Scoring.rank(cfg, state.references, state.weights);
    var sel = Prompt.selectedIds(state, ranking);
    var sliders = {}; Model.SLIDER_KEYS.forEach(function (k) { sliders[k] = Number(cfg[k]); });
    var weights = {}; Model.WEIGHT_KEYS.forEach(function (k) { weights[k] = Number(state.weights[k]); });
    return {
      schema: Prompt.SCHEMA_ID, category: category, generatedAt: nowIso,
      myGame: { name: state.myGame.name, targetPlatform: cfg.platform, sliders: sliders, dimensionProfile: Scoring.profileFromParams(cfg) },
      weights: weights,
      referenceScores: ranking.map(function (m) { return { id: m.refId, name: m.name, status: m.status, matchScore: m.score, coverage: m.coverage }; }),
      selectedReferences: state.references.filter(function (r) { return sel.indexOf(r.id) >= 0; }).map(function (r) {
        var d = {}; Model.DIM_KEYS.forEach(function (k) { d[k] = r.dimensions[k].score; });
        return { id: r.id, name: r.name, status: r.status, platforms: r.platforms.slice(), releaseYear: r.releaseYear, dimensions: d };
      }),
      conflicts: Conflicts.evaluate(cfg).map(function (c) { return { id: c.id, severity: c.severity, title: c.title, explanation: c.explanation, solutions: c.solutions }; }),
      itemExamples: Prompt.itemExamples(catalog, state.references.filter(function (r) { return sel.indexOf(r.id) >= 0; }),
        state.promptExamples === undefined ? Prompt.DEFAULT_EXAMPLES : state.promptExamples)
    };
  };

  // Selected references: the user's explicit pick, or else the top 2 scored matches.
  Prompt.selectedIds = function (state, ranking) {
    var ids = state.references.map(function (r) { return r.id; });
    var sel = (state.selectedRefs || []).filter(function (id) { return ids.indexOf(id) >= 0; });
    if (sel.length) return sel;
    return (ranking || Scoring.rank(state.myGame.config, state.references, state.weights))
      .filter(function (m) { return m.score !== null; }).slice(0, 2).map(function (m) { return m.refId; });
  };

  function num01(x) { return typeof x === 'number' && isFinite(x) && x >= 0 && x <= 100; }
  // Validate against the fixed schema. Returns a list of errors (empty = valid).
  Prompt.validatePayload = function (p) {
    var e = [];
    if (!isObj(p)) return ['payload must be an object'];
    if (p.schema !== Prompt.SCHEMA_ID) e.push('schema must be "' + Prompt.SCHEMA_ID + '"');
    if (Prompt.CATEGORIES.indexOf(p.category) < 0) e.push('category invalid');
    if (typeof p.generatedAt !== 'string' || isNaN(Date.parse(p.generatedAt))) e.push('generatedAt must be an ISO date');
    if (!isObj(p.myGame)) e.push('myGame missing');
    else {
      if (typeof p.myGame.name !== 'string') e.push('myGame.name must be a string');
      if (Model.TARGET_PLATFORMS.indexOf(p.myGame.targetPlatform) < 0) e.push('myGame.targetPlatform invalid');
      if (!isObj(p.myGame.sliders)) e.push('myGame.sliders missing');
      else Model.SLIDER_KEYS.forEach(function (k) { if (!num01(p.myGame.sliders[k])) e.push('myGame.sliders.' + k + ' must be 0-100'); });
      if (!isObj(p.myGame.dimensionProfile)) e.push('myGame.dimensionProfile missing');
      else Model.DIM_KEYS.forEach(function (k) { if (!num01(p.myGame.dimensionProfile[k])) e.push('myGame.dimensionProfile.' + k + ' must be 0-100'); });
    }
    if (!isObj(p.weights)) e.push('weights missing');
    else Model.WEIGHT_KEYS.forEach(function (k) { if (typeof p.weights[k] !== 'number') e.push('weights.' + k + ' must be a number'); });
    if (!Array.isArray(p.referenceScores)) e.push('referenceScores must be an array');
    else p.referenceScores.forEach(function (r, i) {
      if (!isObj(r) || typeof r.id !== 'string' || typeof r.name !== 'string' || !(r.matchScore === null || num01(r.matchScore)))
        e.push('referenceScores[' + i + '] invalid');
    });
    if (!Array.isArray(p.selectedReferences)) e.push('selectedReferences must be an array');
    else p.selectedReferences.forEach(function (r, i) {
      if (!isObj(r) || typeof r.id !== 'string' || !isObj(r.dimensions)) { e.push('selectedReferences[' + i + '] invalid'); return; }
      Model.DIM_KEYS.forEach(function (k) { if (!isScore(r.dimensions[k])) e.push('selectedReferences[' + i + '].dimensions.' + k + ' invalid'); });
    });
    if (!Array.isArray(p.conflicts)) e.push('conflicts must be an array');
    else p.conflicts.forEach(function (c, i) {
      if (!isObj(c) || typeof c.id !== 'string' || !Conflicts.SEVERITY_ORDER[c.severity] || !Array.isArray(c.solutions)) e.push('conflicts[' + i + '] invalid');
    });
    if (!Array.isArray(p.itemExamples)) e.push('itemExamples must be an array');
    else p.itemExamples.forEach(function (x, i) {
      if (!isObj(x) || ['game', 'kind', 'name', 'base', 'category', 'tier', 'damage', 'defense', 'speed', 'requirements', 'other'].some(function (k) { return typeof x[k] !== 'string'; }))
        e.push('itemExamples[' + i + '] invalid');
    });
    return e;
  };

  Prompt.CATEGORY_ASKS = {
    'Items': 'Propose an item and gear system: slots, rarity tiers, affixes, upgrade path and how items leave the economy.',
    'Quests': 'Propose a quest and activity loop: main campaign beats, dailies/weeklies, and how they hand off to the endgame.',
    'Economy': 'Propose an in-game economy: currencies, faucets, sinks, trading rules and inflation controls.',
    'Crafting': 'Propose a crafting system: materials, recipes, failure rules and how crafting interacts with drops and trading.',
    'Progression': 'Propose a progression curve: levels, power milestones, time-to-endgame targets and catch-up mechanics.',
    'PvP': 'Propose PvP modes and balance rules: open-world, arena and guild battles, and how gear power is normalized.',
    'Monetization': 'Propose a monetization plan consistent with the stance below: what is sold, what is never sold, and fairness guardrails.',
    'Anti-Cheat': 'Propose anti-cheat and anti-bot measures suited to this design: server checks, economy monitoring and enforcement.'
  };

  Prompt.buildText = function (payload) {
    var g = payload.myGame, s = g.sliders, L = [];
    L.push('You are a senior action-RPG systems designer. Task category: ' + payload.category + '.');
    L.push(Prompt.CATEGORY_ASKS[payload.category] || '');
    L.push('');
    L.push('My game: "' + g.name + '", target platform ' + g.targetPlatform + '.');
    L.push('Design sliders (0-100): Upgrade Risk ' + s.upgradeRisk + ', Trade Freedom ' + s.tradeFreedom + ' (0 = bound, 100 = free market), Auto-Play Ceiling ' + s.autoPlay +
      ' (0 = manual, 100 = full auto), Monetization ' + s.monetization + ' (0 = cosmetic, 100 = enriched P2W), Campaign-to-Endgame Speed ' + s.campaignSpeed +
      ' (0 = slow burn, 100 = fast reset), Endgame Content Depth ' + s.endgameDepth + '.');
    var sel = payload.selectedReferences.map(function (r) {
      var m = payload.referenceScores.filter(function (x) { return x.id === r.id; })[0];
      return r.name + (m && m.matchScore !== null ? ' (match ' + m.matchScore + '%)' : '') + ' [' + r.status + ']';
    });
    L.push('Closest reference games: ' + (sel.length ? sel.join('; ') : 'none scored yet') + '. Reference scores are my placement of sourced facts unless marked user-edited.');
    if (payload.conflicts.length) {
      L.push('Detected design conflicts to resolve:');
      payload.conflicts.forEach(function (c) { L.push('- [' + c.severity + '] ' + c.title + ': ' + c.explanation); });
    } else L.push('No rule-based design conflicts detected.');
    if (payload.itemExamples.length) {
      var games = {}; payload.itemExamples.forEach(function (x) { games[x.game] = (games[x.game] || 0) + 1; });
      L.push('itemExamples in the JSON holds ' + payload.itemExamples.length + ' real items (' + Object.keys(games).map(function (g) { return games[g] + ' from ' + g; }).join(', ') +
        ') with damage, defense, speed, requirements and modifiers: base items, and where available uniques, set items and runewords. Use them as scale and pacing references (damage per level, requirement curves, tier jumps) when you propose items; give new names and do not copy them.');
    }
    L.push('');
    L.push('Constraints: keep the design original (no names, lore or assets from existing games). Respect the slider values. Address every listed conflict.');
    L.push('Answer with: 1) a short summary, 2) the system design, 3) numbers to start balancing from, 4) risks and how to test them.');
    L.push('The full configuration as JSON follows.');
    return L.join('\n');
  };
})(ARPGWB);
if (typeof module !== 'undefined' && module.exports) module.exports = ARPGWB;
// ==== PURE-CORE-END ====

export default ARPGWB;
