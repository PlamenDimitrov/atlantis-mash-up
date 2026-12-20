-- Five ranged kinds (attack range 5), one at each of the five spots, with melee beside them in random proportions.
-- Levels per spot: 1+ by the city green, 15+ the labyrinth, 25+ the Cyclopean plateau, 35+ both volcano grounds.
-- Health and damage follow the new level by (new + 4) / (old + 4); ranged kinds hit a fifth softer. Placeholders.
UPDATE mob SET level = 1, max_hp = 140, dmg_min = 4, dmg_max = 6, attack_range = 1, spawn_x = 138, spawn_y = 36, spawn_radius = 9, spawn_count = 1, gold_max = 3, exp_reward = 5 WHERE code = 'faun';
UPDATE mob SET level = 2, max_hp = 180, dmg_min = 3, dmg_max = 5, attack_range = 5, spawn_x = 138, spawn_y = 36, spawn_radius = 9, spawn_count = 4, gold_max = 6, exp_reward = 10 WHERE code = 'dryad';
UPDATE mob SET level = 3, max_hp = 400, dmg_min = 5, dmg_max = 8, attack_range = 1, spawn_x = 138, spawn_y = 36, spawn_radius = 9, spawn_count = 6, gold_max = 9, exp_reward = 15 WHERE code = 'treant';
UPDATE mob SET level = 15, max_hp = 710, dmg_min = 13, dmg_max = 19, attack_range = 5, spawn_x = 52, spawn_y = 52, spawn_radius = 9, spawn_count = 5, gold_max = 45, exp_reward = 75 WHERE code = 'labyrinth_guard';
UPDATE mob SET level = 17, max_hp = 900, dmg_min = 20, dmg_max = 28, attack_range = 1, spawn_x = 52, spawn_y = 52, spawn_radius = 9, spawn_count = 2, gold_max = 51, exp_reward = 85 WHERE code = 'bull_fighter';
UPDATE mob SET level = 19, max_hp = 1380, dmg_min = 24, dmg_max = 35, attack_range = 1, spawn_x = 52, spawn_y = 52, spawn_radius = 9, spawn_count = 3, gold_max = 57, exp_reward = 95 WHERE code = 'minotaur';
UPDATE mob SET level = 25, max_hp = 1450, dmg_min = 26, dmg_max = 39, attack_range = 1, spawn_x = 58, spawn_y = 179, spawn_radius = 9, spawn_count = 4, gold_max = 75, exp_reward = 125 WHERE code = 'rock_troll';
UPDATE mob SET level = 27, max_hp = 1970, dmg_min = 16, dmg_max = 25, attack_range = 5, spawn_x = 58, spawn_y = 179, spawn_radius = 9, spawn_count = 2, gold_max = 81, exp_reward = 135 WHERE code = 'stone_golem';
UPDATE mob SET level = 35, max_hp = 2140, dmg_min = 43, dmg_max = 62, attack_range = 1, spawn_x = 180, spawn_y = 186, spawn_radius = 8, spawn_count = 5, gold_max = 105, exp_reward = 175 WHERE code = 'mountain_ogre';
UPDATE mob SET level = 38, max_hp = 3150, dmg_min = 36, dmg_max = 50, attack_range = 5, spawn_x = 180, spawn_y = 186, spawn_radius = 8, spawn_count = 4, gold_max = 114, exp_reward = 190 WHERE code = 'chimera';
UPDATE mob SET level = 35, max_hp = 1500, dmg_min = 33, dmg_max = 45, attack_range = 1, spawn_x = 237, spawn_y = 170, spawn_radius = 8, spawn_count = 4, gold_max = 105, exp_reward = 175 WHERE code = 'nemean_hound';
UPDATE mob SET level = 37, max_hp = 2640, dmg_min = 35, dmg_max = 49, attack_range = 5, spawn_x = 237, spawn_y = 170, spawn_radius = 8, spawn_count = 3, gold_max = 111, exp_reward = 185 WHERE code = 'cyclops';
