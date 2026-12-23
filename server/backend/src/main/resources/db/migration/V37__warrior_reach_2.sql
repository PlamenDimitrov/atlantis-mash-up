-- The Warrior's normal hit reaches twice as far: 2 tiles instead of 1 (2.5 with the half tile every range gets).
UPDATE hero SET attack_range = 2 WHERE hero_class = 'WARRIOR';
CREATE OR REPLACE FUNCTION hero_default_range() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.attack_range = 0 THEN
        NEW.attack_range := CASE NEW.hero_class WHEN 'RIFLE' THEN 7 WHEN 'WARRIOR' THEN 2 ELSE 4 END;
    END IF;
    RETURN NEW;
END $$;
