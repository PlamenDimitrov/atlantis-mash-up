-- What a worn item adds to its hero: damage and armor. First guesses, to be balanced later.
ALTER TABLE item ADD COLUMN dmg   integer NOT NULL DEFAULT 0 CHECK (dmg   BETWEEN 0 AND 10000);
ALTER TABLE item ADD COLUMN armor integer NOT NULL DEFAULT 0 CHECK (armor BETWEEN 0 AND 10000);
UPDATE item SET dmg = 15 WHERE slot = 'WEAPON' AND grade > 0;
UPDATE item SET dmg = 5 WHERE code = 'rifle_offhand_g1';
UPDATE item SET armor = CASE slot WHEN 'ARMOR' THEN 10 WHEN 'PANTS' THEN 8 WHEN 'HELM' THEN 6 WHEN 'OFFHAND' THEN 8 ELSE 4 END
    WHERE grade > 0 AND slot IN ('HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS', 'OFFHAND') AND code <> 'rifle_offhand_g1';
