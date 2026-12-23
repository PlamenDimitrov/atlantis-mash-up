-- The skill trees: three branches a class, eight places a branch (the layout of game/inspiring images/skill menu example.jpeg).
-- Made by a script, then checked in; numbers are changed with a new migration. A hero has one skill point a level from level 2.
-- Every place does something: the class's own skill (0, 1, 2, 4) or a passive with one effect the world reads (World.bonus).
-- First numbers after Path of Exile's small passives (10 % damage, 5 % life, 10 % armour a node): five ranks give about that.
CREATE TABLE skill_branch (
    hero_class text     NOT NULL CHECK (hero_class IN ('RIFLE', 'MAGE', 'WARRIOR', 'MEDIC')),
    branch     smallint NOT NULL CHECK (branch BETWEEN 1 AND 3),
    name       text     NOT NULL,
    PRIMARY KEY (hero_class, branch)
);
ALTER TABLE skill_definition
    ADD COLUMN starting boolean NOT NULL DEFAULT false,            -- every hero of the class has it at rank 1, for free
    ADD COLUMN branch smallint, ADD COLUMN spot smallint CHECK (spot BETWEEN 1 AND 8),
    ADD COLUMN parent_a smallint, ADD COLUMN parent_b smallint,    -- spots of the branch: one of them must be learned
    ADD COLUMN branch_points smallint NOT NULL DEFAULT 0,          -- and so many points spent in the branch
    ADD COLUMN about text NOT NULL DEFAULT '', ADD COLUMN effect text, ADD COLUMN effect_text text,
    ADD CONSTRAINT skill_place UNIQUE (hero_class, branch, spot);
ALTER TABLE skill_rank ADD COLUMN effect_value numeric(6,2) NOT NULL DEFAULT 0;
UPDATE skill_definition SET starting = true;

-- the pressed skills get five ranks like Weapon Bounce
DELETE FROM skill_rank r WHERE r.skill_id = 0 AND r.rank > 1 AND NOT EXISTS (SELECT 1 FROM hero_skill h WHERE h.skill_id = 0 AND h.rank = r.rank);
INSERT INTO skill_rank (skill_id, rank, cooldown_ms, damage_multiplier, cast_range_centitiles, effect_radius_centitiles)
    SELECT r.skill_id, n, r.cooldown_ms, r.damage_multiplier * (1 + 0.10 * (n - 1)), r.cast_range_centitiles, r.effect_radius_centitiles
    FROM skill_rank r CROSS JOIN generate_series(2, 5) n WHERE r.skill_id IN (0, 1, 2) AND r.rank = 1
    ON CONFLICT (skill_id, rank) DO UPDATE SET damage_multiplier = EXCLUDED.damage_multiplier;

INSERT INTO skill_branch (hero_class, branch, name) VALUES
    ('RIFLE', 1, 'POWDER & SHELL'),
    ('RIFLE', 2, 'DEADEYE'),
    ('RIFLE', 3, 'SEA RANGER'),
    ('MAGE', 1, 'RIPTIDE'),
    ('MAGE', 2, 'CORAL MAGIC'),
    ('MAGE', 3, 'DEEP WARD'),
    ('WARRIOR', 1, 'WEAPON MASTER'),
    ('WARRIOR', 2, 'SEA FURY'),
    ('WARRIOR', 3, 'BULWARK'),
    ('MEDIC', 1, 'OCEAN HEALING'),
    ('MEDIC', 2, 'AQUA MEDICINE'),
    ('MEDIC', 3, 'SEA TEMPEST');

UPDATE skill_definition SET branch = 1, spot = 1, about = 'Throws a grenade that bursts among the monsters.' WHERE id = 0;
UPDATE skill_definition SET branch = 1, spot = 1, about = 'A ring of water bursts out among the monsters.' WHERE id = 1;
UPDATE skill_definition SET branch = 1, spot = 1, about = 'Your hits send the weapon on to more monsters.' WHERE id = 4;
UPDATE skill_definition SET branch = 3, spot = 1, about = 'The drone sends out a ripple that hurts monsters and heals friends.' WHERE id = 2;

INSERT INTO skill_definition (id, code, name, hero_class, kind, branch, spot, parent_a, parent_b, branch_points, about, effect, effect_text) VALUES
    (11, 'rifle_wide_burst', 'Wide Burst', 'RIFLE', 'PASSIVE', 1, 2, 1, NULL, 0, 'More powder in every shell.', 'RADIUS', 'Skill area {v} % wider'),
    (12, 'rifle_black_powder', 'Black Powder', 'RIFLE', 'PASSIVE', 1, 3, 1, NULL, 0, 'A hotter charge for the grenade.', 'SKILL', 'Skill damage +{v} %'),
    (13, 'rifle_quick_fuse', 'Quick Fuse', 'RIFLE', 'PASSIVE', 1, 4, 1, 2, 0, 'The next grenade is ready sooner.', 'COOLDOWN', 'Skill cooldown {v} % shorter'),
    (14, 'rifle_shrapnel', 'Shrapnel', 'RIFLE', 'PASSIVE', 1, 5, 3, 4, 4, 'Splinters of brass and coral.', 'SKILL', 'Skill damage +{v} %'),
    (15, 'rifle_shock_wave', 'Shock Wave', 'RIFLE', 'PASSIVE', 1, 6, 2, NULL, 4, 'The blast rolls on like a wave.', 'RADIUS', 'Skill area {v} % wider'),
    (16, 'rifle_salvage', 'Salvage', 'RIFLE', 'PASSIVE', 1, 7, 4, 6, 8, 'Finds coins in what is left.', 'GOLD', 'Gold from monsters +{v} %'),
    (17, 'rifle_depth_charge', 'Depth Charge', 'RIFLE', 'PASSIVE', 1, 8, 5, NULL, 12, 'The heaviest charge the sea has seen.', 'SKILL', 'Skill damage +{v} %'),
    (18, 'rifle_steady_aim', 'Steady Aim', 'RIFLE', 'PASSIVE', 2, 1, NULL, NULL, 0, 'A calm hand and a clear eye.', 'HIT', 'Hit chance +{v} %'),
    (19, 'rifle_sharp_shot', 'Sharp Shot', 'RIFLE', 'PASSIVE', 2, 2, 1, NULL, 0, 'Every shot goes where it hurts.', 'DAMAGE', 'Weapon damage +{v} %'),
    (20, 'rifle_fast_hands', 'Fast Hands', 'RIFLE', 'PASSIVE', 2, 3, 1, NULL, 0, 'Reloads without looking.', 'SPEED', 'Attack speed +{v}'),
    (21, 'rifle_weak_spot', 'Weak Spot', 'RIFLE', 'PASSIVE', 2, 4, 1, 2, 0, 'Knows where the armor ends.', 'CRIT', '{v} % chance to hit twice as hard'),
    (22, 'rifle_hawk_eye', 'Hawk Eye', 'RIFLE', 'PASSIVE', 2, 5, 3, 4, 4, 'Nothing hides from these goggles.', 'HIT', 'Hit chance +{v} %'),
    (23, 'rifle_rapid_fire', 'Rapid Fire', 'RIFLE', 'PASSIVE', 2, 6, 2, NULL, 4, 'The barrel never cools.', 'SPEED', 'Attack speed +{v}'),
    (24, 'rifle_marksman', 'Marksman', 'RIFLE', 'PASSIVE', 2, 7, 4, 6, 8, 'Master of the long barrel.', 'DAMAGE', 'Weapon damage +{v} %'),
    (25, 'rifle_bullseye', 'Bullseye', 'RIFLE', 'PASSIVE', 2, 8, 5, NULL, 12, 'One shot, one splash.', 'CRIT', '{v} % chance to hit twice as hard'),
    (26, 'rifle_tough_hide', 'Tough Hide', 'RIFLE', 'PASSIVE', 3, 1, NULL, NULL, 0, 'Years of salt and wind.', 'HEALTH', 'Health +{v} %'),
    (27, 'rifle_brass_plates', 'Brass Plates', 'RIFLE', 'PASSIVE', 3, 2, 1, NULL, 0, 'Extra plates under the coat.', 'ARMOR', 'Armor +{v} %'),
    (28, 'rifle_second_wind', 'Second Wind', 'RIFLE', 'PASSIVE', 3, 3, 1, NULL, 0, 'A won fight gives new strength.', 'KILL_HEAL', 'A kill heals {v} % more of your health'),
    (29, 'rifle_treasure_nose', 'Treasure Nose', 'RIFLE', 'PASSIVE', 3, 4, 1, 2, 0, 'Smells gold under water.', 'GOLD', 'Gold from monsters +{v} %'),
    (30, 'rifle_sea_legs', 'Sea Legs', 'RIFLE', 'PASSIVE', 3, 5, 3, 4, 4, 'Rolls with every blow.', 'GUARD', 'Monsters hurt you {v} % less'),
    (31, 'rifle_old_sailor', 'Old Sailor', 'RIFLE', 'PASSIVE', 3, 6, 2, NULL, 4, 'Not even the kraken sank him.', 'HEALTH', 'Health +{v} %'),
    (32, 'rifle_diving_armor', 'Diving Armor', 'RIFLE', 'PASSIVE', 3, 7, 4, 6, 8, 'Made for the deep.', 'ARMOR', 'Armor +{v} %'),
    (33, 'rifle_unsinkable', 'Unsinkable', 'RIFLE', 'PASSIVE', 3, 8, 5, NULL, 12, 'He always comes back up.', 'GUARD', 'Monsters hurt you {v} % less'),
    (41, 'mage_wide_tide', 'Wide Tide', 'MAGE', 'PASSIVE', 1, 2, 1, NULL, 0, 'The tide reaches further.', 'RADIUS', 'Skill area {v} % wider'),
    (42, 'mage_undertow', 'Undertow', 'MAGE', 'PASSIVE', 1, 3, 1, NULL, 0, 'The water pulls with more force.', 'SKILL', 'Skill damage +{v} %'),
    (43, 'mage_flowing_mind', 'Flowing Mind', 'MAGE', 'PASSIVE', 1, 4, 1, 2, 0, 'The next spell comes sooner.', 'COOLDOWN', 'Skill cooldown {v} % shorter'),
    (44, 'mage_crushing_wave', 'Crushing Wave', 'MAGE', 'PASSIVE', 1, 5, 3, 4, 4, 'The weight of the whole sea.', 'SKILL', 'Skill damage +{v} %'),
    (45, 'mage_open_sea', 'Open Sea', 'MAGE', 'PASSIVE', 1, 6, 2, NULL, 4, 'No shore can hold it.', 'RADIUS', 'Skill area {v} % wider'),
    (46, 'mage_ebb_and_flow', 'Ebb and Flow', 'MAGE', 'PASSIVE', 1, 7, 4, 6, 8, 'Spell follows spell.', 'COOLDOWN', 'Skill cooldown {v} % shorter'),
    (47, 'mage_tsunami', 'Tsunami', 'MAGE', 'PASSIVE', 1, 8, 5, NULL, 12, 'The last wave is the highest.', 'SKILL', 'Skill damage +{v} %'),
    (48, 'mage_coral_staff', 'Coral Staff', 'MAGE', 'PASSIVE', 2, 1, NULL, NULL, 0, 'The staff remembers the reef.', 'DAMAGE', 'Weapon damage +{v} %'),
    (49, 'mage_clear_sight', 'Clear Sight', 'MAGE', 'PASSIVE', 2, 2, 1, NULL, 0, 'Sees through troubled water.', 'HIT', 'Hit chance +{v} %'),
    (50, 'mage_swift_current', 'Swift Current', 'MAGE', 'PASSIVE', 2, 3, 1, NULL, 0, 'Casts as fast as a stream.', 'SPEED', 'Attack speed +{v}'),
    (51, 'mage_sharp_coral', 'Sharp Coral', 'MAGE', 'PASSIVE', 2, 4, 1, 2, 0, 'Edges that cut deep.', 'CRIT', '{v} % chance to hit twice as hard'),
    (52, 'mage_pearl_focus', 'Pearl Focus', 'MAGE', 'PASSIVE', 2, 5, 3, 4, 4, 'A pearl gathers the light.', 'DAMAGE', 'Weapon damage +{v} %'),
    (53, 'mage_rushing_stream', 'Rushing Stream', 'MAGE', 'PASSIVE', 2, 6, 2, NULL, 4, 'The stream becomes a river.', 'SPEED', 'Attack speed +{v}'),
    (54, 'mage_deep_focus', 'Deep Focus', 'MAGE', 'PASSIVE', 2, 7, 4, 6, 8, 'One thought, one target.', 'HIT', 'Hit chance +{v} %'),
    (55, 'mage_heart_of_the_reef', 'Heart of the Reef', 'MAGE', 'PASSIVE', 2, 8, 5, NULL, 12, 'The reef strikes with her.', 'CRIT', '{v} % chance to hit twice as hard'),
    (56, 'mage_water_shell', 'Water Shell', 'MAGE', 'PASSIVE', 3, 1, NULL, NULL, 0, 'A thin shell of hard water.', 'ARMOR', 'Armor +{v} %'),
    (57, 'mage_life_spring', 'Life Spring', 'MAGE', 'PASSIVE', 3, 2, 1, NULL, 0, 'A spring that never dries.', 'HEALTH', 'Health +{v} %'),
    (58, 'mage_soul_tide', 'Soul Tide', 'MAGE', 'PASSIVE', 3, 3, 1, NULL, 0, 'The tide brings strength back.', 'KILL_HEAL', 'A kill heals {v} % more of your health'),
    (59, 'mage_mist_veil', 'Mist Veil', 'MAGE', 'PASSIVE', 3, 4, 1, 2, 0, 'Blows get lost in the mist.', 'GUARD', 'Monsters hurt you {v} % less'),
    (60, 'mage_pearl_hunter', 'Pearl Hunter', 'MAGE', 'PASSIVE', 3, 5, 3, 4, 4, 'Pearls sell well.', 'GOLD', 'Gold from monsters +{v} %'),
    (61, 'mage_deep_spring', 'Deep Spring', 'MAGE', 'PASSIVE', 3, 6, 2, NULL, 4, 'Water from the bottom of the sea.', 'HEALTH', 'Health +{v} %'),
    (62, 'mage_ice_shell', 'Ice Shell', 'MAGE', 'PASSIVE', 3, 7, 4, 6, 8, 'The shell freezes hard.', 'ARMOR', 'Armor +{v} %'),
    (63, 'mage_abyss_ward', 'Abyss Ward', 'MAGE', 'PASSIVE', 3, 8, 5, NULL, 12, 'The deep protects its own.', 'GUARD', 'Monsters hurt you {v} % less'),
    (71, 'warrior_long_throw', 'Long Throw', 'WARRIOR', 'PASSIVE', 1, 2, 1, NULL, 0, 'The weapon flies further.', 'RADIUS', 'Skill area {v} % wider'),
    (72, 'warrior_heavy_throw', 'Heavy Throw', 'WARRIOR', 'PASSIVE', 1, 3, 1, NULL, 0, 'It lands with all his weight.', 'SKILL', 'Skill damage +{v} %'),
    (73, 'warrior_sharp_edge', 'Sharp Edge', 'WARRIOR', 'PASSIVE', 1, 4, 1, 2, 0, 'Ground on coral every morning.', 'DAMAGE', 'Weapon damage +{v} %'),
    (74, 'warrior_returning_tide', 'Returning Tide', 'WARRIOR', 'PASSIVE', 1, 5, 3, 4, 4, 'It comes back faster than it left.', 'SKILL', 'Skill damage +{v} %'),
    (75, 'warrior_far_shore', 'Far Shore', 'WARRIOR', 'PASSIVE', 1, 6, 2, NULL, 4, 'No monster is too far.', 'RADIUS', 'Skill area {v} % wider'),
    (76, 'warrior_blade_dance', 'Blade Dance', 'WARRIOR', 'PASSIVE', 1, 7, 4, 6, 8, 'One move flows into the next.', 'SPEED', 'Attack speed +{v}'),
    (77, 'warrior_storm_of_steel', 'Storm of Steel', 'WARRIOR', 'PASSIVE', 1, 8, 5, NULL, 12, 'The weapon becomes a storm.', 'SKILL', 'Skill damage +{v} %'),
    (78, 'warrior_battle_cry', 'Battle Cry', 'WARRIOR', 'PASSIVE', 2, 1, NULL, NULL, 0, 'Heard on every shore.', 'DAMAGE', 'Weapon damage +{v} %'),
    (79, 'warrior_wild_swing', 'Wild Swing', 'WARRIOR', 'PASSIVE', 2, 2, 1, NULL, 0, 'No time to think.', 'SPEED', 'Attack speed +{v}'),
    (80, 'warrior_sure_strike', 'Sure Strike', 'WARRIOR', 'PASSIVE', 2, 3, 1, NULL, 0, 'The blade finds its way.', 'HIT', 'Hit chance +{v} %'),
    (81, 'warrior_fury', 'Fury', 'WARRIOR', 'PASSIVE', 2, 4, 1, 2, 0, 'Anger like a storm tide.', 'CRIT', '{v} % chance to hit twice as hard'),
    (82, 'warrior_shark_bite', 'Shark Bite', 'WARRIOR', 'PASSIVE', 2, 5, 3, 4, 4, 'Bites and does not let go.', 'DAMAGE', 'Weapon damage +{v} %'),
    (83, 'warrior_frenzy', 'Frenzy', 'WARRIOR', 'PASSIVE', 2, 6, 2, NULL, 4, 'Blood in the water.', 'SPEED', 'Attack speed +{v}'),
    (84, 'warrior_kraken_grip', 'Kraken Grip', 'WARRIOR', 'PASSIVE', 2, 7, 4, 6, 8, 'What he grabs stays grabbed.', 'HIT', 'Hit chance +{v} %'),
    (85, 'warrior_wrath_of_the_sea', 'Wrath of the Sea', 'WARRIOR', 'PASSIVE', 2, 8, 5, NULL, 12, 'The sea itself strikes.', 'CRIT', '{v} % chance to hit twice as hard'),
    (86, 'warrior_thick_skin', 'Thick Skin', 'WARRIOR', 'PASSIVE', 3, 1, NULL, NULL, 0, 'It takes more than teeth.', 'HEALTH', 'Health +{v} %'),
    (87, 'warrior_bronze_guard', 'Bronze Guard', 'WARRIOR', 'PASSIVE', 3, 2, 1, NULL, 0, 'Old bronze, still good.', 'ARMOR', 'Armor +{v} %'),
    (88, 'warrior_victory', 'Victory', 'WARRIOR', 'PASSIVE', 3, 3, 1, NULL, 0, 'Winning is the best medicine.', 'KILL_HEAL', 'A kill heals {v} % more of your health'),
    (89, 'warrior_shield_wall', 'Shield Wall', 'WARRIOR', 'PASSIVE', 3, 4, 1, 2, 0, 'Stands like a wall.', 'GUARD', 'Monsters hurt you {v} % less'),
    (90, 'warrior_war_loot', 'War Loot', 'WARRIOR', 'PASSIVE', 3, 5, 3, 4, 4, 'To the winner the gold.', 'GOLD', 'Gold from monsters +{v} %'),
    (91, 'warrior_giant_heart', 'Giant Heart', 'WARRIOR', 'PASSIVE', 3, 6, 2, NULL, 4, 'A heart as big as a drum.', 'HEALTH', 'Health +{v} %'),
    (92, 'warrior_coral_armor', 'Coral Armor', 'WARRIOR', 'PASSIVE', 3, 7, 4, 6, 8, 'Coral grows over the plates.', 'ARMOR', 'Armor +{v} %'),
    (93, 'warrior_sea_fortress', 'Sea Fortress', 'WARRIOR', 'PASSIVE', 3, 8, 5, NULL, 12, 'The waves break on him.', 'GUARD', 'Monsters hurt you {v} % less'),
    (100, 'medic_tidal_mend', 'Tidal Mend', 'MEDIC', 'PASSIVE', 1, 1, NULL, NULL, 0, 'A surging wave that mends wounds.', 'HEAL', 'Your healing +{v} %'),
    (101, 'medic_aqua_ward', 'Aqua Ward', 'MEDIC', 'PASSIVE', 1, 2, 1, NULL, 0, 'A bubble of calm water around you.', 'GUARD', 'Monsters hurt you {v} % less'),
    (102, 'medic_serum_infusion', 'Serum Infusion', 'MEDIC', 'PASSIVE', 1, 3, 1, NULL, 0, 'A shot of serum after every fight.', 'KILL_HEAL', 'A kill heals {v} % more of your health'),
    (103, 'medic_aquatic_revive', 'Aquatic Revive', 'MEDIC', 'PASSIVE', 1, 4, 1, 2, 0, 'Water of life in your veins.', 'HEALTH', 'Health +{v} %'),
    (104, 'medic_bubble_aegis', 'Bubble Aegis', 'MEDIC', 'PASSIVE', 1, 5, 3, 4, 4, 'The bubble hardens to a shield.', 'GUARD', 'Monsters hurt you {v} % less'),
    (105, 'medic_coral_blessing', 'Coral Blessing', 'MEDIC', 'PASSIVE', 1, 6, 2, NULL, 4, 'The reef shares its strength.', 'HEALTH', 'Health +{v} %'),
    (106, 'medic_coral_surge', 'Coral Surge', 'MEDIC', 'PASSIVE', 1, 7, 4, 6, 8, 'Healing that grows like coral.', 'HEAL', 'Your healing +{v} %'),
    (107, 'medic_deep_sea_cleansing', 'Deep-Sea Cleansing', 'MEDIC', 'PASSIVE', 1, 8, 5, NULL, 12, 'The deep washes every wound away.', 'HEAL', 'Your healing +{v} %'),
    (108, 'medic_drone_tuning', 'Drone Tuning', 'MEDIC', 'PASSIVE', 2, 1, NULL, NULL, 0, 'Fresh oil and clean water for the drone.', 'SUMMON', 'Drone and Skeleton Archer damage +{v} %'),
    (109, 'medic_bone_polish', 'Bone Polish', 'MEDIC', 'PASSIVE', 2, 2, 1, NULL, 0, 'The Skeleton Archer likes to shine.', 'SUMMON', 'Drone and Skeleton Archer damage +{v} %'),
    (110, 'medic_medic_coat', 'Medic Coat', 'MEDIC', 'PASSIVE', 2, 3, 1, NULL, 0, 'Plates sewn into the coat.', 'ARMOR', 'Armor +{v} %'),
    (111, 'medic_steady_hands', 'Steady Hands', 'MEDIC', 'PASSIVE', 2, 4, 1, 2, 0, 'A surgeon never misses.', 'HIT', 'Hit chance +{v} %'),
    (112, 'medic_overclock', 'Overclock', 'MEDIC', 'PASSIVE', 2, 5, 3, 4, 4, 'The little engine runs hot.', 'SUMMON', 'Drone and Skeleton Archer damage +{v} %'),
    (113, 'medic_field_funds', 'Field Funds', 'MEDIC', 'PASSIVE', 2, 6, 2, NULL, 4, 'Good care has its price.', 'GOLD', 'Gold from monsters +{v} %'),
    (114, 'medic_diving_suit', 'Diving Suit', 'MEDIC', 'PASSIVE', 2, 7, 4, 6, 8, 'Safe down to the deepest ward.', 'ARMOR', 'Armor +{v} %'),
    (115, 'medic_living_aquarium', 'Living Aquarium', 'MEDIC', 'PASSIVE', 2, 8, 5, NULL, 12, 'Even the fish help.', 'SUMMON', 'Drone and Skeleton Archer damage +{v} %'),
    (117, 'medic_wide_ripple', 'Wide Ripple', 'MEDIC', 'PASSIVE', 3, 2, 1, NULL, 0, 'The ripple runs further.', 'RADIUS', 'Skill area {v} % wider'),
    (118, 'medic_sharp_beam', 'Sharp Beam', 'MEDIC', 'PASSIVE', 3, 3, 1, NULL, 0, 'The relic burns brighter.', 'DAMAGE', 'Weapon damage +{v} %'),
    (119, 'medic_fast_pulse', 'Fast Pulse', 'MEDIC', 'PASSIVE', 3, 4, 1, 2, 0, 'The next ripple comes sooner.', 'COOLDOWN', 'Skill cooldown {v} % shorter'),
    (120, 'medic_rough_sea', 'Rough Sea', 'MEDIC', 'PASSIVE', 3, 5, 3, 4, 4, 'The ripple becomes a wave.', 'SKILL', 'Skill damage +{v} %'),
    (121, 'medic_lightning_rod', 'Lightning Rod', 'MEDIC', 'PASSIVE', 3, 6, 2, NULL, 4, 'Water and lightning, a bad mix.', 'CRIT', '{v} % chance to hit twice as hard'),
    (122, 'medic_quick_relic', 'Quick Relic', 'MEDIC', 'PASSIVE', 3, 7, 4, 6, 8, 'The relic hums.', 'SPEED', 'Attack speed +{v}'),
    (123, 'medic_eye_of_the_storm', 'Eye of the Storm', 'MEDIC', 'PASSIVE', 3, 8, 5, NULL, 12, 'Calm inside, storm outside.', 'SKILL', 'Skill damage +{v} %');

INSERT INTO skill_rank (skill_id, rank, effect_value, cooldown_ms, damage_multiplier, cast_range_centitiles, effect_radius_centitiles)
    SELECT id, rank, value, 0, 0, 0, 0 FROM (VALUES
    (11,1,3), (11,2,6), (11,3,9), (11,4,12), (11,5,15), (12,1,3), (12,2,6), (12,3,9), (12,4,12), (12,5,15),
    (13,1,2), (13,2,4), (13,3,6), (13,4,8), (13,5,10), (14,1,6), (14,2,12), (14,3,18), (15,1,6), (15,2,12),
    (15,3,18), (16,1,8), (16,2,16), (16,3,24), (17,1,15), (18,1,1), (18,2,2), (18,3,3), (18,4,4), (18,5,5),
    (19,1,2), (19,2,4), (19,3,6), (19,4,8), (19,5,10), (20,1,1), (20,2,2), (20,3,3), (20,4,4), (20,5,5),
    (21,1,1), (21,2,2), (21,3,3), (21,4,4), (21,5,5), (22,1,2), (22,2,4), (22,3,6), (23,1,2), (23,2,4),
    (23,3,6), (24,1,4), (24,2,8), (24,3,12), (25,1,5), (26,1,1), (26,2,2), (26,3,3), (26,4,4), (26,5,5),
    (27,1,2), (27,2,4), (27,3,6), (27,4,8), (27,5,10), (28,1,1), (28,2,2), (28,3,3), (28,4,4), (28,5,5),
    (29,1,4), (29,2,8), (29,3,12), (29,4,16), (29,5,20), (30,1,2), (30,2,4), (30,3,6), (31,1,2), (31,2,4),
    (31,3,6), (32,1,4), (32,2,8), (32,3,12), (33,1,5), (41,1,3), (41,2,6), (41,3,9), (41,4,12), (41,5,15),
    (42,1,3), (42,2,6), (42,3,9), (42,4,12), (42,5,15), (43,1,2), (43,2,4), (43,3,6), (43,4,8), (43,5,10),
    (44,1,6), (44,2,12), (44,3,18), (45,1,6), (45,2,12), (45,3,18), (46,1,4), (46,2,8), (46,3,12), (47,1,15),
    (48,1,2), (48,2,4), (48,3,6), (48,4,8), (48,5,10), (49,1,1), (49,2,2), (49,3,3), (49,4,4), (49,5,5),
    (50,1,1), (50,2,2), (50,3,3), (50,4,4), (50,5,5), (51,1,1), (51,2,2), (51,3,3), (51,4,4), (51,5,5),
    (52,1,4), (52,2,8), (52,3,12), (53,1,2), (53,2,4), (53,3,6), (54,1,2), (54,2,4), (54,3,6), (55,1,5),
    (56,1,2), (56,2,4), (56,3,6), (56,4,8), (56,5,10), (57,1,1), (57,2,2), (57,3,3), (57,4,4), (57,5,5),
    (58,1,1), (58,2,2), (58,3,3), (58,4,4), (58,5,5), (59,1,1), (59,2,2), (59,3,3), (59,4,4), (59,5,5),
    (60,1,8), (60,2,16), (60,3,24), (61,1,2), (61,2,4), (61,3,6), (62,1,4), (62,2,8), (62,3,12), (63,1,5),
    (71,1,3), (71,2,6), (71,3,9), (71,4,12), (71,5,15), (72,1,3), (72,2,6), (72,3,9), (72,4,12), (72,5,15),
    (73,1,2), (73,2,4), (73,3,6), (73,4,8), (73,5,10), (74,1,6), (74,2,12), (74,3,18), (75,1,6), (75,2,12),
    (75,3,18), (76,1,2), (76,2,4), (76,3,6), (77,1,15), (78,1,2), (78,2,4), (78,3,6), (78,4,8), (78,5,10),
    (79,1,1), (79,2,2), (79,3,3), (79,4,4), (79,5,5), (80,1,1), (80,2,2), (80,3,3), (80,4,4), (80,5,5),
    (81,1,1), (81,2,2), (81,3,3), (81,4,4), (81,5,5), (82,1,4), (82,2,8), (82,3,12), (83,1,2), (83,2,4),
    (83,3,6), (84,1,2), (84,2,4), (84,3,6), (85,1,5), (86,1,1), (86,2,2), (86,3,3), (86,4,4), (86,5,5),
    (87,1,2), (87,2,4), (87,3,6), (87,4,8), (87,5,10), (88,1,1), (88,2,2), (88,3,3), (88,4,4), (88,5,5),
    (89,1,1), (89,2,2), (89,3,3), (89,4,4), (89,5,5), (90,1,8), (90,2,16), (90,3,24), (91,1,2), (91,2,4),
    (91,3,6), (92,1,4), (92,2,8), (92,3,12), (93,1,5), (100,1,4), (100,2,8), (100,3,12), (100,4,16), (100,5,20),
    (101,1,1), (101,2,2), (101,3,3), (101,4,4), (101,5,5), (102,1,1), (102,2,2), (102,3,3), (102,4,4), (102,5,5),
    (103,1,1), (103,2,2), (103,3,3), (103,4,4), (103,5,5), (104,1,2), (104,2,4), (104,3,6), (105,1,2), (105,2,4),
    (105,3,6), (106,1,8), (106,2,16), (106,3,24), (107,1,20), (108,1,4), (108,2,8), (108,3,12), (108,4,16), (108,5,20),
    (109,1,4), (109,2,8), (109,3,12), (109,4,16), (109,5,20), (110,1,2), (110,2,4), (110,3,6), (110,4,8), (110,5,10),
    (111,1,1), (111,2,2), (111,3,3), (111,4,4), (111,5,5), (112,1,8), (112,2,16), (112,3,24), (113,1,8), (113,2,16),
    (113,3,24), (114,1,4), (114,2,8), (114,3,12), (115,1,20), (117,1,3), (117,2,6), (117,3,9), (117,4,12), (117,5,15),
    (118,1,2), (118,2,4), (118,3,6), (118,4,8), (118,5,10), (119,1,2), (119,2,4), (119,3,6), (119,4,8), (119,5,10),
    (120,1,6), (120,2,12), (120,3,18), (121,1,2), (121,2,4), (121,3,6), (122,1,2), (122,2,4), (122,3,6), (123,1,15)) v (id, rank, value);

-- a new hero gets only its class's own skill
CREATE OR REPLACE FUNCTION hero_starting_skills() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO hero_skill (hero_id, skill_id, rank)
        SELECT NEW.id, s.id, 1 FROM skill_definition s WHERE s.hero_class = NEW.hero_class AND s.starting;
    RETURN NEW;
END $$;
