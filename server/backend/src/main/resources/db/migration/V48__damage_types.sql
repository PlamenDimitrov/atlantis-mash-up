-- Magic damage (Mage, Medic) is reduced by magic_armor, physical (Rifle, Warrior) by armor. Equal for now: nobody hits harder or softer.
ALTER TABLE mob ADD COLUMN magic_armor integer NOT NULL DEFAULT 0 CHECK (magic_armor >= 0);
UPDATE mob SET magic_armor = armor;

-- The chances of a hero's normal hit, in hundredths of a percent. Everyone starts at 0; items and the game will raise them.
ALTER TABLE hero ADD COLUMN double_chance smallint NOT NULL DEFAULT 0 CHECK (double_chance BETWEEN 0 AND 10000);
ALTER TABLE hero ADD COLUMN true_strike_chance smallint NOT NULL DEFAULT 0 CHECK (true_strike_chance BETWEEN 0 AND 10000);
ALTER TABLE hero ADD COLUMN fatal_chance smallint NOT NULL DEFAULT 0 CHECK (fatal_chance BETWEEN 0 AND 10000);
