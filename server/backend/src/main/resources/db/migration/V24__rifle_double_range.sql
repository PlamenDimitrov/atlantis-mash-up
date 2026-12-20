-- The rifle reaches twice as far: 12 tiles instead of 6 (its grenade is thrown within the same range).
UPDATE hero SET attack_range = 12 WHERE hero_class = 'RIFLE';
CREATE OR REPLACE FUNCTION hero_default_range() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.attack_range = 0 THEN
        NEW.attack_range := CASE NEW.hero_class WHEN 'RIFLE' THEN 12 WHEN 'WARRIOR' THEN 1 ELSE 4 END;
    END IF;
    RETURN NEW;
END $$;
