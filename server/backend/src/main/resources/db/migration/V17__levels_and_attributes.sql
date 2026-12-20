-- Experience, levels and the three attributes. A level gives 5 points; free points are not stored, they are
-- 5 * (level - 1) + 170 - (strength + agility + energy). A new hero has 70 in its class's attribute and 50 in the others.
ALTER TABLE hero ADD COLUMN exp bigint NOT NULL DEFAULT 0 CHECK (exp >= 0);      -- within the current level
ALTER TABLE hero ADD COLUMN strength integer NOT NULL DEFAULT 50 CHECK (strength BETWEEN 0 AND 65000);
ALTER TABLE hero ADD COLUMN agility integer NOT NULL DEFAULT 50 CHECK (agility BETWEEN 0 AND 65000);
ALTER TABLE hero ADD COLUMN energy integer NOT NULL DEFAULT 50 CHECK (energy BETWEEN 0 AND 65000);

UPDATE hero SET strength = CASE hero_class WHEN 'WARRIOR' THEN 70 ELSE 50 END,
                agility = CASE hero_class WHEN 'RIFLE' THEN 70 ELSE 50 END,
                energy = CASE WHEN hero_class IN ('MAGE', 'MEDIC') THEN 70 ELSE 50 END;

CREATE FUNCTION hero_start_attributes() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    NEW.strength := CASE NEW.hero_class WHEN 'WARRIOR' THEN 70 ELSE 50 END;
    NEW.agility := CASE NEW.hero_class WHEN 'RIFLE' THEN 70 ELSE 50 END;
    NEW.energy := CASE WHEN NEW.hero_class IN ('MAGE', 'MEDIC') THEN 70 ELSE 50 END;
    RETURN NEW;
END $$;
CREATE TRIGGER hero_start_attributes BEFORE INSERT ON hero FOR EACH ROW EXECUTE FUNCTION hero_start_attributes();

-- Experience a kill gives its killer; a first guess, five a level.
ALTER TABLE mob ADD COLUMN exp_reward integer NOT NULL DEFAULT 0 CHECK (exp_reward BETWEEN 0 AND 1000000000);
UPDATE mob SET exp_reward = level * 5;
