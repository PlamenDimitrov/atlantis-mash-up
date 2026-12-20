-- One skill for every class. Radius and range are hundredths of a tile; multipliers are of the hero's own damage roll
-- (the grenade still does a flat 5000). The warrior's splash is not pressed: it goes with the normal attack.
UPDATE skill_rank SET cooldown_ms = 3000 WHERE skill_id = 0;

INSERT INTO skill_definition (id, code, name, hero_class) VALUES
    (1, 'mage_riptide_nova', 'Riptide Nova', 'MAGE'),
    (2, 'medic_drone_ripple', 'Drone Ripple', 'MEDIC'),
    (3, 'warrior_splash', 'Splash', 'WARRIOR');
INSERT INTO skill_rank (skill_id, rank, cooldown_ms, damage_multiplier, cast_range_centitiles, effect_radius_centitiles) VALUES
    (1, 1, 3000, 4.00, 448, 367),
    (2, 1, 3000, 3.00, 448, 367),
    (3, 1, 1500, 1.50, 142, 150);

-- Every hero starts with its class's skills, the new ones by trigger, the existing ones here.
CREATE OR REPLACE FUNCTION hero_starting_skills() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO hero_skill (hero_id, skill_id, rank) SELECT NEW.id, s.id, 1 FROM skill_definition s WHERE s.hero_class = NEW.hero_class;
    RETURN NEW;
END $$;
INSERT INTO hero_skill (hero_id, skill_id, rank)
    SELECT h.id, s.id, 1 FROM hero h JOIN skill_definition s ON s.hero_class = h.hero_class
    ON CONFLICT DO NOTHING;
