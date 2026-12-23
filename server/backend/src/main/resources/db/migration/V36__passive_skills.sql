-- Two kinds of skill: ACTIVE is pressed and has a cooldown, PASSIVE works by itself. Weapon Bounce is passive: every normal
-- hit that lands sends the weapon on to the next monsters. Each bounce does bounce_percent of a normal hit (40 = 60 % less),
-- so there is no cooldown, no cast range and no extra damage on the first hit any more.
ALTER TABLE skill_definition ADD COLUMN kind text NOT NULL DEFAULT 'ACTIVE' CHECK (kind IN ('ACTIVE', 'PASSIVE'));
UPDATE skill_definition SET kind = 'PASSIVE' WHERE id = 4;
UPDATE skill_rank SET cooldown_ms = 0, damage_multiplier = 1.00, cast_range_centitiles = 0 WHERE skill_id = 4;
