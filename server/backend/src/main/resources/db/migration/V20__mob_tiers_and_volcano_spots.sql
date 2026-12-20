-- Three tiers of monsters on a map: 0 mob (the lowest), 1 elite, 2 boss. The client marks each spot by its tier.
ALTER TABLE mob ADD COLUMN tier SMALLINT NOT NULL DEFAULT 0 CHECK (tier BETWEEN 0 AND 2);
-- The volcano's monsters move from beside the lava flow to two open grounds, one on each side of it.
UPDATE mob SET spawn_x = 180, spawn_y = 186, spawn_radius = 8 WHERE code IN ('cyclops', 'chimera');
UPDATE mob SET spawn_x = 237, spawn_y = 170, spawn_radius = 8 WHERE code = 'nemean_hound';
