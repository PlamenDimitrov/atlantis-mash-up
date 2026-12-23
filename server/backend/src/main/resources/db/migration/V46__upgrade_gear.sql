-- Upgrading gear with stones: architecture/game-mechanics/upgrade-gear/README.md
ALTER TABLE item DROP CONSTRAINT item_slot_check;
ALTER TABLE item ADD CONSTRAINT item_slot_check CHECK (slot IN ('HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS', 'WEAPON', 'OFFHAND', 'POTION', 'UPGRADE'));
INSERT INTO item (id, code, name, description, hero_class, slot, grade, width, height) VALUES
    (991, 'upgrade_stone_weapon', 'Weapon Upgrade Stone', 'Upgrades weapons, the revolver and the drone. Comes from recycling a rare one.', NULL, 'UPGRADE', 1, 1, 1),
    (992, 'upgrade_stone_armor', 'Armor Upgrade Stone', 'Upgrades helm, armor, gloves, pants, boots and shield. Comes from recycling a rare one.', NULL, 'UPGRADE', 1, 1, 1);

-- plus: the upgrade level. plus_fails: the failures since the last safe level (every third one).
ALTER TABLE item_instance ADD COLUMN plus smallint NOT NULL DEFAULT 0 CHECK (plus BETWEEN 0 AND 200);
ALTER TABLE item_instance ADD COLUMN plus_fails smallint NOT NULL DEFAULT 0 CHECK (plus_fails BETWEEN 0 AND 250);

-- What reaching each level takes: stones and gold for every attempt, the chance, and after how many failures in its range
-- (three levels) the upgrades succeed until the next safe level. A grade g item goes up to 15 * g. First guesses.
CREATE TABLE upgrade_step (
    level        smallint PRIMARY KEY CHECK (level >= 1),
    stones       smallint NOT NULL CHECK (stones >= 1),
    gold         integer  NOT NULL CHECK (gold >= 0),
    chance       smallint NOT NULL CHECK (chance BETWEEN 1 AND 100),
    sure_after   smallint NOT NULL CHECK (sure_after BETWEEN 1 AND 250)
);
INSERT INTO upgrade_step (level, stones, gold, chance, sure_after) VALUES
    (1, 1, 100, 60, 3),
    (2, 1, 200, 60, 3),
    (3, 2, 300, 60, 3),
    (4, 2, 400, 45, 6),
    (5, 3, 500, 45, 6),
    (6, 3, 600, 45, 6),
    (7, 4, 700, 30, 10),
    (8, 5, 800, 30, 10),
    (9, 6, 900, 30, 10),
    (10, 7, 1000, 22, 14),
    (11, 8, 1100, 22, 14),
    (12, 9, 1200, 22, 14),
    (13, 10, 1300, 15, 18),
    (14, 11, 1400, 15, 18),
    (15, 12, 1500, 15, 18),
    (16, 13, 1600, 14, 20),
    (17, 14, 1700, 14, 20),
    (18, 15, 1800, 14, 20),
    (19, 16, 1900, 13, 22),
    (20, 17, 2000, 13, 22),
    (21, 18, 2100, 13, 22),
    (22, 19, 2200, 12, 24),
    (23, 20, 2300, 12, 24),
    (24, 21, 2400, 12, 24),
    (25, 22, 2500, 11, 27),
    (26, 23, 2600, 11, 27),
    (27, 24, 2700, 11, 27),
    (28, 25, 2800, 10, 30),
    (29, 26, 2900, 10, 30),
    (30, 27, 3000, 10, 30);
