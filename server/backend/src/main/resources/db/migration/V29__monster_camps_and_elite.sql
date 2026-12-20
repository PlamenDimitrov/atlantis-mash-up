-- Monster camps to farm: every kind of normal monster stands close together on its own open ground, far enough from the
-- other camps that they do not follow each other, and is back one second after it dies. Levels climb from camp to camp;
-- a monster's experience is a thirtieth of what a hero of the camp's level needs, so about 30 kills are a level at the
-- start in a camp and many more by the time the hero is ready for the next one. Health is about four hits of a hero of
-- that level with the points in the class's damage attribute. First numbers, to be tuned in play.
UPDATE mob SET level = 1, max_hp = 190, armor = 4, dmg_min = 5, dmg_max = 8, spawn_x = 138, spawn_y = 36, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 3, exp_reward = 33 WHERE code = 'faun';
UPDATE mob SET level = 3, max_hp = 230, armor = 5, dmg_min = 6, dmg_max = 9, spawn_x = 138, spawn_y = 22, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 9, exp_reward = 48 WHERE code = 'dryad';
UPDATE mob SET level = 6, max_hp = 280, armor = 7, dmg_min = 7, dmg_max = 10, spawn_x = 124, spawn_y = 36, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 18, exp_reward = 83 WHERE code = 'treant';
UPDATE mob SET level = 10, max_hp = 350, armor = 9, dmg_min = 8, dmg_max = 13, spawn_x = 53, spawn_y = 52, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 30, exp_reward = 172 WHERE code = 'labyrinth_guard';
UPDATE mob SET level = 14, max_hp = 410, armor = 11, dmg_min = 10, dmg_max = 15, spawn_x = 39, spawn_y = 52, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 42, exp_reward = 357 WHERE code = 'bull_fighter';
UPDATE mob SET level = 18, max_hp = 480, armor = 13, dmg_min = 11, dmg_max = 17, spawn_x = 67, spawn_y = 52, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 54, exp_reward = 740 WHERE code = 'minotaur';
UPDATE mob SET level = 23, max_hp = 560, armor = 15, dmg_min = 13, dmg_max = 20, spawn_x = 58, spawn_y = 179, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 69, exp_reward = 1840 WHERE code = 'rock_troll';
UPDATE mob SET level = 28, max_hp = 630, armor = 18, dmg_min = 15, dmg_max = 22, spawn_x = 58, spawn_y = 165, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 84, exp_reward = 4579 WHERE code = 'stone_golem';
UPDATE mob SET level = 33, max_hp = 700, armor = 20, dmg_min = 17, dmg_max = 25, spawn_x = 230, spawn_y = 170, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 99, exp_reward = 11394 WHERE code = 'nemean_hound';
UPDATE mob SET level = 38, max_hp = 760, armor = 23, dmg_min = 18, dmg_max = 28, spawn_x = 216, spawn_y = 170, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 114, exp_reward = 28352 WHERE code = 'cyclops';
UPDATE mob SET level = 43, max_hp = 830, armor = 25, dmg_min = 20, dmg_max = 30, spawn_x = 180, spawn_y = 186, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 129, exp_reward = 70549 WHERE code = 'mountain_ogre';
UPDATE mob SET level = 46, max_hp = 870, armor = 27, dmg_min = 21, dmg_max = 32, spawn_x = 180, spawn_y = 172, spawn_radius = 3,
    spawn_count = 8, respawn_seconds = 1, gold_max = 138, exp_reward = 121909 WHERE code = 'chimera';

-- The one elite (tier 1), east of the volcano. It reuses the Chimera's model, larger (the client's mob list, id 14).
INSERT INTO mob (id, code, name, region, level, max_hp, armor, dmg_min, dmg_max, hit_chance, map_id, spawn_x, spawn_y, spawn_radius,
                 spawn_count, respawn_seconds, attack_range, attack_speed, gold_max, exp_reward, tier)
    VALUES (14, 'elder_chimera', 'Elder Chimera', 'Mount Volcanus', 40, 5000, 30, 45, 70, 85, 1, 236, 204, 1, 1, 30, 1, 90, 400, 153101, 1);

UPDATE mob SET exp_reward = 1895925 WHERE code = 'cetus';
