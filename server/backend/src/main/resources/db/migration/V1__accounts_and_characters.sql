-- The ids are sent over the network later: never reuse or renumber them.
CREATE TABLE game_map (
    id   smallint PRIMARY KEY,
    name text NOT NULL UNIQUE
);
INSERT INTO game_map (id, name) VALUES (1, 'LandCity'), (2, 'UnderwaterCity'), (3, 'Dungeon');

CREATE TABLE account (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username      text NOT NULL,
    password_hash text NOT NULL,
    created_at    timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX account_username_key ON account (lower(username));

CREATE TABLE hero (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES account (id) ON DELETE CASCADE,
    -- Five slots, one hero per slot: the database itself enforces "up to 5 per account".
    slot       smallint NOT NULL CHECK (slot BETWEEN 1 AND 5),
    name       text NOT NULL,
    hero_class text NOT NULL CHECK (hero_class IN ('RIFLE', 'MAGE', 'WARRIOR', 'MEDIC')),
    map_id     smallint NOT NULL REFERENCES game_map (id),
    tile_x     smallint NOT NULL CHECK (tile_x BETWEEN 0 AND 255),
    tile_y     smallint NOT NULL CHECK (tile_y BETWEEN 0 AND 255),
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT hero_slot_key UNIQUE (account_id, slot)
);
CREATE UNIQUE INDEX hero_name_key ON hero (lower(name));
