-- Normal mobs only hit; spells are for elites and bosses. What they had is still in V51 and V52.
DELETE FROM mob_spell s USING mob m WHERE m.id = s.mob_id AND m.tier = 0;
