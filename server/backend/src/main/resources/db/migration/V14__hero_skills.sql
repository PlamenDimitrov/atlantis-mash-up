-- Hero skills and their ranks. Ranges are integer hundredths of a tile (150 = 1.50 tiles).

CREATE TABLE skill_definition (
    id         smallint PRIMARY KEY CHECK (id BETWEEN 0 AND 255),   -- the protocol's u8 skill number: never reused
    code       text NOT NULL UNIQUE,
    name       text NOT NULL,
    hero_class text NOT NULL CHECK (hero_class IN ('RIFLE', 'MAGE', 'WARRIOR', 'MEDIC'))
);

CREATE TABLE skill_rank (
    skill_id                smallint     NOT NULL REFERENCES skill_definition (id) ON DELETE CASCADE,
    rank                    smallint     NOT NULL CHECK (rank >= 1),
    cooldown_ms             integer      NOT NULL CHECK (cooldown_ms >= 0),
    damage_multiplier       numeric(6,2) NOT NULL CHECK (damage_multiplier >= 0),
    cast_range_centitiles   integer      NOT NULL CHECK (cast_range_centitiles BETWEEN 0 AND 25500),
    effect_radius_centitiles integer     NOT NULL CHECK (effect_radius_centitiles BETWEEN 0 AND 25500),
    PRIMARY KEY (skill_id, rank)
);

CREATE TABLE hero_skill (
    hero_id  bigint   NOT NULL REFERENCES hero (id) ON DELETE CASCADE,
    skill_id smallint NOT NULL,
    rank     smallint NOT NULL,
    PRIMARY KEY (hero_id, skill_id),
    FOREIGN KEY (skill_id, rank) REFERENCES skill_rank (skill_id, rank)
);

-- A hero only holds skills of its own class, whoever writes the row.
CREATE FUNCTION hero_skill_class() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM hero h JOIN skill_definition s ON s.hero_class = h.hero_class
                   WHERE h.id = NEW.hero_id AND s.id = NEW.skill_id) THEN
        RAISE EXCEPTION 'skill % is not for the class of hero %', NEW.skill_id, NEW.hero_id USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER hero_skill_class BEFORE INSERT OR UPDATE ON hero_skill FOR EACH ROW EXECUTE FUNCTION hero_skill_class();

INSERT INTO skill_definition (id, code, name, hero_class) VALUES (0, 'rifle_grenade', 'Bloody Grenade', 'RIFLE');
-- First guesses. 648 and 245 cover the same tiles as the grenade does today (range 6, radius 2).
INSERT INTO skill_rank (skill_id, rank, cooldown_ms, damage_multiplier, cast_range_centitiles, effect_radius_centitiles) VALUES
    (0, 1, 10000, 3.00, 648, 245),
    (0, 2, 9000, 3.50, 648, 245);

-- Rifle heroes start with the grenade: the new ones by trigger, the existing ones here.
CREATE FUNCTION hero_starting_skills() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.hero_class = 'RIFLE' THEN
        INSERT INTO hero_skill (hero_id, skill_id, rank) VALUES (NEW.id, 0, 1);
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER hero_starting_skills AFTER INSERT ON hero FOR EACH ROW EXECUTE FUNCTION hero_starting_skills();

INSERT INTO hero_skill (hero_id, skill_id, rank) SELECT id, 0, 1 FROM hero WHERE hero_class = 'RIFLE';
