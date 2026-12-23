-- The warrior's Splash (3) is dropped, its number is never reused. Instead: Weapon Bounce, a pressed skill. He throws the
-- weapon he holds; it hits the target and jumps on to the nearest monster it has not hit yet. effect_radius is how far
-- one jump reaches (347 = 3 tiles). A bounce does bounce_percent of a full hit (40 = 60 % less). Each rank: one more bounce.
DELETE FROM hero_skill WHERE skill_id = 3;
DELETE FROM skill_definition WHERE id = 3;

ALTER TABLE skill_rank ADD COLUMN bounces smallint NOT NULL DEFAULT 0 CHECK (bounces BETWEEN 0 AND 20);
ALTER TABLE skill_rank ADD COLUMN bounce_percent smallint NOT NULL DEFAULT 0 CHECK (bounce_percent BETWEEN 0 AND 100);

INSERT INTO skill_definition (id, code, name, hero_class) VALUES (4, 'warrior_weapon_bounce', 'Weapon Bounce', 'WARRIOR');
INSERT INTO skill_rank (skill_id, rank, cooldown_ms, damage_multiplier, cast_range_centitiles, effect_radius_centitiles, bounces, bounce_percent)
    SELECT 4, r, 3000, 2.00, 347, 347, r, 40 FROM generate_series(1, 5) r;
INSERT INTO hero_skill (hero_id, skill_id, rank) SELECT id, 4, 1 FROM hero WHERE hero_class = 'WARRIOR';
