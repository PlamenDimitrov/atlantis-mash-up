-- The first boss (tier 2): Cetus, alone in the shallow lake in the middle of Land City's map.
-- Back after 30 seconds while we build; an hour later. Numbers are placeholders (no monster data in the workbench).
INSERT INTO mob (id, code, name, region, level, max_hp, armor, dmg_min, dmg_max, hit_chance, map_id, spawn_x, spawn_y, spawn_radius,
                 spawn_count, respawn_seconds, attack_range, attack_speed, gold_max, exp_reward, tier)
    VALUES (13, 'cetus', 'Cetus', 'The Shallow Lake', 50, 20000, 30, 70, 100, 85, 1, 128, 116, 3, 1, 30, 2, 70, 150, 2500, 2);
