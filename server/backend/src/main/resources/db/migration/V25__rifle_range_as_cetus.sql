-- Twice the reach was too much: the rifle is back to 6 tiles, the same as Cetus.
UPDATE hero SET attack_range = 6 WHERE hero_class = 'RIFLE';
CREATE OR REPLACE FUNCTION hero_default_range() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.attack_range = 0 THEN
        NEW.attack_range := CASE NEW.hero_class WHEN 'RIFLE' THEN 6 WHEN 'WARRIOR' THEN 1 ELSE 4 END;
    END IF;
    RETURN NEW;
END $$;
