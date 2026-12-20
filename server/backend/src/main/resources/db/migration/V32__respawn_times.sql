-- Respawn times: normal monsters 2 s, the elite 15 s, the boss 30 s.
UPDATE mob SET respawn_seconds = CASE tier WHEN 0 THEN 2 WHEN 1 THEN 15 ELSE 30 END;
-- Three more monsters in every normal camp (11 instead of 8).
UPDATE mob SET spawn_count = 11 WHERE tier = 0;

-- A quest may need a hero level before auto mode tries it (auto farms a fitting camp until then).
ALTER TABLE quest ADD COLUMN min_level smallint NOT NULL DEFAULT 1;
UPDATE quest SET min_level = CASE
    WHEN kind = 'VISIT' THEN 8
    WHEN mob_id = 14 THEN 38
    WHEN mob_id = 13 THEN 46
    WHEN mob_id = 8 THEN 13
    WHEN mob_id = 9 THEN 9
    WHEN mob_id = 12 THEN 5
    ELSE 1 END;
-- the skill quest is done at the Woodlands camp
UPDATE quest SET visit_x = 138, visit_y = 36 WHERE kind = 'SKILL';
