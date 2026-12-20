-- What heroes do, for balancing and for finding cheats. Written in batches by EventLog; the game never reads it.
-- kind: KILL (a monster id, b exp, c hero health % after), DEATH (a monster id that killed it), LEVEL (a new level),
-- QUEST_TAKE and QUEST_DONE (a step), RARE (a item id), RECYCLE (a gold), AUTO_ON, AUTO_OFF, LOGIN, LOGOUT.
-- auto: the hero was in auto mode.
CREATE TABLE game_event (
    id         bigserial PRIMARY KEY,
    at         timestamptz NOT NULL DEFAULT now(),
    hero_id    bigint      NOT NULL,
    kind       text        NOT NULL,
    auto       boolean     NOT NULL DEFAULT false,
    map_id     smallint    NOT NULL DEFAULT 0,
    hero_level smallint    NOT NULL DEFAULT 0,
    a          integer     NOT NULL DEFAULT 0,
    b          integer     NOT NULL DEFAULT 0,
    c          integer     NOT NULL DEFAULT 0
);
CREATE INDEX game_event_hero_at ON game_event (hero_id, at);
CREATE INDEX game_event_kind_at ON game_event (kind, at);

-- Balance views: per monster and hero level, how the fights go.
CREATE VIEW balance_kills AS
SELECT a AS mob_id, hero_level, auto, count(*) AS kills, round(avg(c), 1) AS avg_hp_percent_after, sum(b) AS exp
FROM game_event WHERE kind = 'KILL' GROUP BY a, hero_level, auto;

CREATE VIEW balance_deaths AS
SELECT a AS mob_id, hero_level, auto, count(*) AS deaths FROM game_event WHERE kind = 'DEATH' GROUP BY a, hero_level, auto;
