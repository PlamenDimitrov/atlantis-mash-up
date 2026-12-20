-- One quest line a class, done in order. A quest is taken and handed in at the Land City keeper.
-- kind: KILL (need monsters of mob_id), SKILL (use the class skill need times), VISIT (reach a tile of a map).
CREATE TABLE quest (
    hero_class  text     NOT NULL,
    step        smallint NOT NULL CHECK (step >= 1),
    title       text     NOT NULL,
    description text     NOT NULL,
    kind        text     NOT NULL CHECK (kind IN ('KILL', 'SKILL', 'VISIT')),
    mob_id      smallint REFERENCES mob (id),
    need        integer  NOT NULL DEFAULT 1 CHECK (need BETWEEN 1 AND 10000),
    map_id      integer  NOT NULL DEFAULT 1,
    visit_x     smallint NOT NULL DEFAULT 0,
    visit_y     smallint NOT NULL DEFAULT 0,
    reward_gold integer  NOT NULL DEFAULT 0,
    reward_exp  integer  NOT NULL DEFAULT 0,
    reward_rare_weapon boolean NOT NULL DEFAULT false,
    PRIMARY KEY (hero_class, step)
);

-- Where a hero is in its line: the step it is on, whether it has taken it, and how far it got.
CREATE TABLE hero_quest (
    hero_id  bigint   PRIMARY KEY REFERENCES hero (id) ON DELETE CASCADE,
    step     smallint NOT NULL DEFAULT 1,
    accepted boolean  NOT NULL DEFAULT false,
    progress integer  NOT NULL DEFAULT 0
);

INSERT INTO quest (hero_class, step, title, description, kind, mob_id, need, visit_x, visit_y, reward_gold, reward_exp, reward_rare_weapon) VALUES
    ('WARRIOR', 1, 'Fauns at the Gate',   'Fauns raid the woodland road. Drive them off.',              'KILL',  11,   30, 0, 0,  200,    1000, false),
    ('WARRIOR', 2, 'Roots of Trouble',    'The treants have turned on the woodcutters. Break them.',    'KILL',  12,   40, 0, 0,  400,    3000, false),
    ('WARRIOR', 3, 'Into the Labyrinth',  'Scout the Minotaur Labyrinth and see what stirs there.',     'VISIT', NULL,  1, 53, 52, 300,  2000, false),
    ('WARRIOR', 4, 'Horns and Steel',     'Bull Fighters drill for war. Thin their ranks.',             'KILL',   8,   60, 0, 0,  900,   20000, false),
    ('WARRIOR', 5, 'The Elder Beast',     'A great Chimera rules the ground east of the volcano.',      'KILL',  14,    1, 0, 0, 2000,  150000, false),
    ('WARRIOR', 6, 'Terror of the Lake',  'Cetus, the sea monster of the shallow lake, must fall.',     'KILL',  13,    1, 0, 0, 5000, 1500000, true),
    ('MEDIC',   1, 'The Herb Grounds',    'Dryads keep us from the herbs. Clear them away.',            'KILL',  10,   30, 0, 0,  200,    1000, false),
    ('MEDIC',   2, 'Field Practice',      'Use your drone ripple in the field until it is second nature.', 'SKILL', NULL, 10, 0, 0, 300,   2000, false),
    ('MEDIC',   3, 'The Lost Patrol',     'A patrol never came back from the Labyrinth. Find it.',      'VISIT', NULL,  1, 53, 52, 300,  2000, false),
    ('MEDIC',   4, 'No One Left Behind',  'The Labyrinth Guards took the patrol. Make them pay.',       'KILL',   9,   60, 0, 0,  900,   15000, false),
    ('MEDIC',   5, 'The Elder Beast',     'A great Chimera rules the ground east of the volcano.',      'KILL',  14,    1, 0, 0, 2000,  150000, false),
    ('MEDIC',   6, 'Terror of the Lake',  'Cetus, the sea monster of the shallow lake, must fall.',     'KILL',  13,    1, 0, 0, 5000, 1500000, true);
