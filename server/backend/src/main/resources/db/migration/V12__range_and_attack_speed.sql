-- Attack range in tiles, kept per hero and per monster, and attack speed where 100 is the base (200 swings twice as often).
ALTER TABLE hero ADD COLUMN attack_range smallint NOT NULL DEFAULT 0 CHECK (attack_range BETWEEN 0 AND 20);
ALTER TABLE hero ALTER COLUMN attack_speed SET DEFAULT 100;
UPDATE hero SET attack_speed = 100,
    attack_range = CASE hero_class WHEN 'RIFLE' THEN 6 WHEN 'WARRIOR' THEN 1 ELSE 4 END;

-- A new hero gets the range of its class.
CREATE FUNCTION hero_default_range() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.attack_range = 0 THEN
        NEW.attack_range := CASE NEW.hero_class WHEN 'RIFLE' THEN 6 WHEN 'WARRIOR' THEN 1 ELSE 4 END;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER hero_range BEFORE INSERT ON hero FOR EACH ROW EXECUTE FUNCTION hero_default_range();

ALTER TABLE mob ADD COLUMN attack_range smallint NOT NULL DEFAULT 1 CHECK (attack_range BETWEEN 1 AND 20);
ALTER TABLE mob ADD COLUMN attack_speed smallint NOT NULL DEFAULT 100 CHECK (attack_speed BETWEEN 10 AND 1000);
ALTER TABLE mob DROP COLUMN attack_ms;
