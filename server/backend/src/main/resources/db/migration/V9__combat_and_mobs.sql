-- Combat stats of every hero, and the monsters of the game with the area each one spawns in.
-- Hero: damage is a range (a roll between dmg_min and dmg_max), hit_chance is a percent, attack_speed 45 means
-- one attack every 2000 / (1 + 45 / 100) = about 1380 ms. Damage taken = roll * 100 / (100 + armor of the target).
ALTER TABLE hero ADD COLUMN dmg_min      integer NOT NULL DEFAULT 30 CHECK (dmg_min BETWEEN 0 AND 100000);
ALTER TABLE hero ADD COLUMN dmg_max      integer NOT NULL DEFAULT 40 CHECK (dmg_max BETWEEN 0 AND 100000);
ALTER TABLE hero ADD COLUMN hit_chance   integer NOT NULL DEFAULT 85 CHECK (hit_chance BETWEEN 0 AND 100);
ALTER TABLE hero ADD COLUMN armor        integer NOT NULL DEFAULT 20 CHECK (armor BETWEEN 0 AND 100000);
ALTER TABLE hero ADD COLUMN attack_speed integer NOT NULL DEFAULT 45 CHECK (attack_speed BETWEEN 0 AND 1000);
ALTER TABLE hero ADD CONSTRAINT hero_damage_check CHECK (dmg_min <= dmg_max);

-- Mob ids are sent over the network (u8): never reuse or renumber them. The thumbnail is admin-ui/public/mobs/<code>.png.
-- Level, health, armor and damage are first guesses to be balanced later. One spawn area per mob: map, centre tile,
-- radius in tiles, how many stand there at once, and the seconds a dead one takes to come back.
CREATE TABLE mob (
    id              smallint PRIMARY KEY,
    code            text    NOT NULL UNIQUE,
    name            text    NOT NULL,
    region          text    NOT NULL,
    level           integer NOT NULL CHECK (level BETWEEN 1 AND 999),
    max_hp          integer NOT NULL CHECK (max_hp BETWEEN 1 AND 10000000),
    armor           integer NOT NULL CHECK (armor >= 0),
    dmg_min         integer NOT NULL CHECK (dmg_min >= 0),
    dmg_max         integer NOT NULL CHECK (dmg_max >= dmg_min),
    hit_chance      integer NOT NULL DEFAULT 80 CHECK (hit_chance BETWEEN 0 AND 100),
    attack_ms       integer NOT NULL DEFAULT 2000 CHECK (attack_ms >= 200),
    map_id          integer NOT NULL REFERENCES game_map (id),
    spawn_x         integer NOT NULL CHECK (spawn_x BETWEEN 0 AND 255),
    spawn_y         integer NOT NULL CHECK (spawn_y BETWEEN 0 AND 255),
    spawn_radius    integer NOT NULL CHECK (spawn_radius BETWEEN 0 AND 100),
    spawn_count     integer NOT NULL CHECK (spawn_count BETWEEN 0 AND 100),
    respawn_seconds integer NOT NULL CHECK (respawn_seconds BETWEEN 1 AND 86400)
);

INSERT INTO mob (id, code, name, region, level, max_hp, armor, dmg_min, dmg_max, attack_ms, map_id, spawn_x, spawn_y, spawn_radius, spawn_count, respawn_seconds) VALUES
    (1,  'rock_troll',      'Rock Troll',      'Cyclopean Mountains', 14,  900, 14, 16, 24, 2200, 1,  58, 179, 9, 4, 30),
    (2,  'stone_golem',     'Stone Golem',     'Cyclopean Mountains', 18, 1400, 30, 14, 22, 2600, 1,  58, 179, 9, 3, 45),
    (3,  'mountain_ogre',   'Mountain Ogre',   'Cyclopean Mountains', 16, 1100, 12, 22, 32, 2400, 1,  58, 179, 9, 4, 35),
    (4,  'cyclops',         'Cyclops',         'Mount Volcanus',      24, 1800, 20, 30, 42, 2400, 1, 207, 178, 9, 3, 60),
    (5,  'chimera',         'Chimera',         'Mount Volcanus',      28, 2400, 24, 34, 48, 2000, 1, 207, 178, 9, 2, 90),
    (6,  'nemean_hound',    'Nemean Hound',    'Mount Volcanus',      22, 1000, 16, 22, 30, 1400, 1, 207, 178, 9, 4, 40),
    (7,  'minotaur',        'Minotaur',        'Minotaur Labyrinth',  21, 1500, 18, 26, 38, 2200, 1,  52,  52, 9, 3, 50),
    (8,  'bull_fighter',    'Bull Fighter',    'Minotaur Labyrinth',  17,  900, 13, 20, 28, 1800, 1,  52,  52, 9, 4, 35),
    (9,  'labyrinth_guard', 'Labyrinth Guard', 'Minotaur Labyrinth',  12,  600, 20, 14, 20, 1800, 1,  52,  52, 9, 4, 30),
    (10, 'dryad',           'Dryad',           'Dryad Woodlands',      8,  350,  6,  8, 12, 1800, 1, 138,  36, 9, 4, 25),
    (11, 'faun',            'Faun',            'Dryad Woodlands',      6,  280,  5,  7, 11, 1600, 1, 138,  36, 9, 5, 25),
    (12, 'treant',          'Treant',          'Dryad Woodlands',     10,  800, 22, 10, 16, 2600, 1, 138,  36, 9, 2, 40);
