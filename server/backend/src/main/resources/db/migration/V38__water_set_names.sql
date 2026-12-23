-- Grade 1 is the Water set for every hero: one name for the whole set instead of Ranger, Apprentice, Squire and Healer.
UPDATE item SET name = 'Water ' || CASE slot
        WHEN 'HELM' THEN 'Helm' WHEN 'ARMOR' THEN 'Armor' WHEN 'GLOVES' THEN 'Gloves' WHEN 'PANTS' THEN 'Pants' WHEN 'BOOTS' THEN 'Boots'
        WHEN 'WEAPON' THEN CASE hero_class WHEN 'RIFLE' THEN 'Rifle' WHEN 'MAGE' THEN 'Staff' WHEN 'WARRIOR' THEN 'Sword' ELSE 'Relic' END
        ELSE CASE hero_class WHEN 'RIFLE' THEN 'Revolver' WHEN 'MEDIC' THEN 'Drone' ELSE 'Shield' END END
    WHERE grade = 1 AND hero_class IN ('RIFLE', 'MAGE', 'WARRIOR', 'MEDIC');
