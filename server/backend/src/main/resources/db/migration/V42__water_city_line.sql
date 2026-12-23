-- Water City (map 2): its monsters, the quest lines of the Rifle and the Mage, and the teleport list of the map screen.
-- Every monster has the level, strength and rewards of the Land City one beside it, so both starting cities are equally hard.
INSERT INTO mob (id, code, name, region, level, max_hp, armor, dmg_min, dmg_max, hit_chance, map_id, spawn_x, spawn_y, spawn_radius,
                 spawn_count, respawn_seconds, attack_range, attack_speed, gold_max, exp_reward, tier)
SELECT w.id, w.code, w.name, w.region, l.level, l.max_hp, l.armor, l.dmg_min, l.dmg_max, l.hit_chance, 2, w.x, w.y, l.spawn_radius,
       l.spawn_count, l.respawn_seconds, w.reach, l.attack_speed, l.gold_max, l.exp_reward, l.tier
FROM (VALUES
    (16, 'reef_piranha',       'Reef Piranha',       'Shallow Reefs',     44,  96, 1, 'faun'),
    (17, 'spikeback_puffer',   'Spikeback Puffer',   'Shallow Reefs',     62,  96, 5, 'dryad'),
    (18, 'razor_barracuda',    'Razor Barracuda',    'Triton Corridors', 116, 109, 1, 'treant'),
    (19, 'lancer_swordfish',   'Lancer Swordfish',   'Triton Corridors',  53, 185, 1, 'labyrinth_guard'),
    (20, 'venom_lionfish',     'Venom Lionfish',     'Hippokampos Grove', 146, 92, 5, 'bull_fighter'),
    (21, 'thornback_ray',      'Thornback Ray',      'Hippokampos Grove', 170, 80, 5, 'minotaur'),
    (22, 'trench_moray',       'Trench Moray',       'Hippokampos Grove', 140, 59, 1, 'rock_troll'),
    (23, 'ironshell_crab',     'Ironshell Crab',     'Hippokampos Grove', 158, 16, 1, 'stone_golem'),
    (24, 'hammerhead_crusher', 'Hammerhead Crusher', 'Eastern Rise',     199,  32, 1, 'nemean_hound'),
    (25, 'storm_eel',          'Storm Eel',          'Eastern Rise',     218,  46, 5, 'cyclops'),
    (26, 'abyss_angler',       'Abyss Angler',       'Gorgon Depths',    221, 159, 5, 'mountain_ogre'),
    (27, 'magma_gulper',       'Magma Gulper',       'Gorgon Depths',    205, 198, 1, 'chimera'),
    (28, 'old_ironjaw',        'Old Ironjaw',        'Gorgon Depths',    238, 180, 2, 'elder_chimera'),
    (29, 'kraken',             'Kraken',             'Kraken Lair',      188, 222, 6, 'cetus')
) AS w (id, code, name, region, x, y, reach, twin) JOIN mob l ON l.code = w.twin;

INSERT INTO quest (hero_class, step, title, description, kind, mob_id, need, map_id, visit_x, visit_y, reward_gold, reward_exp, reward_rare_weapon, min_level) VALUES
    ('RIFLE', 1, 'Teeth in the Shallows', 'Reef Piranhas snap at everyone who leaves the dome. Drive them off.',       'KILL',  16,   30, 2, 0, 0,  200,    1000, false, 1),
    ('RIFLE', 2, 'Clear the Crossing',    'Razor Barracudas hold the crossing of the Triton Corridors. Open it.',      'KILL',  18,   40, 2, 0, 0,  400,    3000, false, 5),
    ('RIFLE', 3, 'The Western Corridor',  'Scout the old corridor in the west and see what still swims there.',        'VISIT', NULL,  1, 2, 28, 156, 300, 2000, false, 8),
    ('RIFLE', 4, 'Broken Lances',         'Lancer Swordfish guard the northern gate. Out-shoot them.',                 'KILL',  19,   60, 2, 0, 0,  900,   15000, false, 9),
    ('RIFLE', 5, 'Old Ironjaw',           'An ancient beast full of harpoons rules the Gorgon Depths. Bring it down.', 'KILL',  28,    1, 2, 0, 0, 2000,  150000, false, 38),
    ('RIFLE', 6, 'Wake of the Kraken',    'The Kraken holds a piece of the broken clock. Take it back.',               'KILL',  29,    1, 2, 0, 0, 5000, 1500000, true, 46),
    ('MAGE',  1, 'Spikes in the Reef',    'Spikeback Puffers poison the reef gardens. Clear them away.',               'KILL',  17,   30, 2, 0, 0,  200,    1000, false, 1),
    ('MAGE',  2, 'The Tide Obeys',        'Use your water nova among the piranhas until it is second nature.',         'SKILL', NULL, 10, 2, 44, 96, 300, 2000, false, 1),
    ('MAGE',  3, 'The Silent Nymphs',     'The nymphs of the grotto have gone quiet. Go and see why.',                 'VISIT', NULL,  1, 2, 96, 55, 300, 2000, false, 8),
    ('MAGE',  4, 'Venom in the Grove',    'Venom Lionfish spoil the water of the Hippokampos Grove. End it.',          'KILL',  20,   60, 2, 0, 0,  900,   20000, false, 13),
    ('MAGE',  5, 'Old Ironjaw',           'An ancient beast full of harpoons rules the Gorgon Depths. Bring it down.', 'KILL',  28,    1, 2, 0, 0, 2000,  150000, false, 38),
    ('MAGE',  6, 'Wake of the Kraken',    'The Kraken holds a piece of the broken clock. Take it back.',               'KILL',  29,    1, 2, 0, 0, 5000, 1500000, true, 46);

-- The maps a hero may teleport to from the map screen, for free, and the level it needs. NULL: not on the list yet.
ALTER TABLE game_map ADD COLUMN teleport_level smallint CHECK (teleport_level >= 1);
UPDATE game_map SET teleport_level = 70 WHERE id IN (1, 2);
