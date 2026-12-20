-- The rifle reaches a little past Cetus: range 7 (7.5 tiles, the half tile every range gets).
UPDATE hero SET attack_range = 7 WHERE hero_class = 'RIFLE';
CREATE OR REPLACE FUNCTION hero_default_range() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.attack_range = 0 THEN
        NEW.attack_range := CASE NEW.hero_class WHEN 'RIFLE' THEN 7 WHEN 'WARRIOR' THEN 1 ELSE 4 END;
    END IF;
    RETURN NEW;
END $$;
