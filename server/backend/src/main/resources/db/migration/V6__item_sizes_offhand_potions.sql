-- Item sizes in the inventory grid (cells wide x high), a second-hand slot, and potions.
-- Armour pieces (helm, armor, gloves, pants, boots) are 2x2, weapons 1x3, shields 2x2, the pistol 1x2, potions 1x1.
ALTER TABLE item ALTER COLUMN hero_class DROP NOT NULL;          -- no class: every hero can use it (potions)
ALTER TABLE item DROP CONSTRAINT item_slot_check;
ALTER TABLE item ADD CONSTRAINT item_slot_check
    CHECK (slot IN ('HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS', 'WEAPON', 'OFFHAND', 'POTION'));
ALTER TABLE item ADD COLUMN width  smallint NOT NULL DEFAULT 1 CHECK (width  BETWEEN 1 AND 8);
ALTER TABLE item ADD COLUMN height smallint NOT NULL DEFAULT 1 CHECK (height BETWEEN 1 AND 8);
UPDATE item SET width = 2, height = 2 WHERE slot IN ('HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS');
UPDATE item SET width = 1, height = 3 WHERE slot = 'WEAPON';

-- Potions stack: a hero carries a number of them in one place.
ALTER TABLE hero_item ADD COLUMN quantity integer NOT NULL DEFAULT 1 CHECK (quantity BETWEEN 1 AND 999);

-- Second hand: a shield for everyone but the rifle hero, who can hold only a pistol (slow shots, big damage).
-- Ids follow class * 100 + slot * 10 + grade with slot 7; potions have no class and ids from 981.
INSERT INTO item (id, code, name, description, hero_class, slot, grade, width, height) VALUES
    (171, 'rifle_offhand_g1',   'Ranger Pistol',  'The rifle hero''s only second weapon. Fires now and then with a slow cooldown, for big damage.', 'RIFLE',   'OFFHAND', 1, 1, 2),
    (271, 'mage_offhand_g1',    'Apprentice Shield', '', 'MAGE',    'OFFHAND', 1, 2, 2),
    (371, 'warrior_offhand_g1', 'Squire Shield',  '', 'WARRIOR', 'OFFHAND', 1, 2, 2),
    (471, 'medic_offhand_g1',   'Healer Shield',  '', 'MEDIC',   'OFFHAND', 1, 2, 2);
INSERT INTO item (id, code, name, description, hero_class, slot, grade, width, height) VALUES
    (981, 'potion_health_small', 'Small Health Potion', 'Restores health. Used, not worn.', NULL, 'POTION', 1, 1, 1),
    (982, 'potion_mana_small',   'Small Mana Potion',   'Restores mana. Used, not worn.',   NULL, 'POTION', 1, 1, 1);
