-- Hero health and mana, items, and what each hero carries.
-- Item ids are sent over the network later: never reuse or renumber them. id = class * 100 + slot * 10 + grade
-- (class 1 rifle, 2 mage, 3 warrior, 4 medic; slot 1 helm, 2 armor, 3 gloves, 4 pants, 5 boots, 6 weapon).
ALTER TABLE hero ADD COLUMN max_hp   integer NOT NULL DEFAULT 300 CHECK (max_hp BETWEEN 1 AND 100000);
ALTER TABLE hero ADD COLUMN hp       integer NOT NULL DEFAULT 300 CHECK (hp >= 0);
ALTER TABLE hero ADD COLUMN max_mana integer NOT NULL DEFAULT 300 CHECK (max_mana BETWEEN 0 AND 100000);
ALTER TABLE hero ADD COLUMN mana     integer NOT NULL DEFAULT 300 CHECK (mana >= 0);
ALTER TABLE hero ADD CONSTRAINT hero_health_check CHECK (hp <= max_hp AND mana <= max_mana);

CREATE TABLE item (
    id          smallint PRIMARY KEY,
    code        text NOT NULL UNIQUE,         -- the Unreal asset: SKM_<Hero>_<Slot>_G<grade>
    name        text NOT NULL,
    description text NOT NULL DEFAULT '',
    hero_class  text NOT NULL CHECK (hero_class IN ('RIFLE', 'MAGE', 'WARRIOR', 'MEDIC')),
    slot        text NOT NULL CHECK (slot IN ('HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS', 'WEAPON')),
    -- Grade 0 is the basic clothes every hero wears under its gear: never visible as an item, never equipped.
    grade       smallint NOT NULL CHECK (grade BETWEEN 0 AND 9),
    thumb       bytea,                        -- PNG, 128 px
    image       bytea,                        -- PNG, up to 1024 px
    image_at    timestamptz
);

CREATE TABLE hero_item (
    hero_id  bigint   NOT NULL REFERENCES hero (id) ON DELETE CASCADE,
    item_id  smallint NOT NULL REFERENCES item (id),
    equipped boolean  NOT NULL DEFAULT false,
    PRIMARY KEY (hero_id, item_id)
);

INSERT INTO item (id, code, name, hero_class, slot, grade) VALUES
    (111, 'rifle_helm_g1', 'Ranger Helm', 'RIFLE', 'HELM', 1),
    (120, 'rifle_armor_g0', 'Leather Tunic', 'RIFLE', 'ARMOR', 0),
    (121, 'rifle_armor_g1', 'Ranger Armor', 'RIFLE', 'ARMOR', 1),
    (130, 'rifle_gloves_g0', 'Leather Gloves', 'RIFLE', 'GLOVES', 0),
    (131, 'rifle_gloves_g1', 'Ranger Gloves', 'RIFLE', 'GLOVES', 1),
    (140, 'rifle_pants_g0', 'Leather Trousers', 'RIFLE', 'PANTS', 0),
    (141, 'rifle_pants_g1', 'Ranger Pants', 'RIFLE', 'PANTS', 1),
    (150, 'rifle_boots_g0', 'Leather Boots', 'RIFLE', 'BOOTS', 0),
    (151, 'rifle_boots_g1', 'Ranger Boots', 'RIFLE', 'BOOTS', 1),
    (161, 'rifle_weapon_g1', 'Ranger Rifle', 'RIFLE', 'WEAPON', 1),
    (211, 'mage_helm_g1', 'Apprentice Helm', 'MAGE', 'HELM', 1),
    (220, 'mage_armor_g0', 'Leather Tunic', 'MAGE', 'ARMOR', 0),
    (221, 'mage_armor_g1', 'Apprentice Armor', 'MAGE', 'ARMOR', 1),
    (230, 'mage_gloves_g0', 'Leather Gloves', 'MAGE', 'GLOVES', 0),
    (231, 'mage_gloves_g1', 'Apprentice Gloves', 'MAGE', 'GLOVES', 1),
    (240, 'mage_pants_g0', 'Leather Trousers', 'MAGE', 'PANTS', 0),
    (241, 'mage_pants_g1', 'Apprentice Pants', 'MAGE', 'PANTS', 1),
    (250, 'mage_boots_g0', 'Leather Boots', 'MAGE', 'BOOTS', 0),
    (251, 'mage_boots_g1', 'Apprentice Boots', 'MAGE', 'BOOTS', 1),
    (261, 'mage_weapon_g1', 'Apprentice Staff', 'MAGE', 'WEAPON', 1),
    (320, 'warrior_armor_g0', 'Leather Tunic', 'WARRIOR', 'ARMOR', 0),
    (321, 'warrior_armor_g1', 'Squire Armor', 'WARRIOR', 'ARMOR', 1),
    (330, 'warrior_gloves_g0', 'Leather Gloves', 'WARRIOR', 'GLOVES', 0),
    (331, 'warrior_gloves_g1', 'Squire Gloves', 'WARRIOR', 'GLOVES', 1),
    (340, 'warrior_pants_g0', 'Leather Trousers', 'WARRIOR', 'PANTS', 0),
    (341, 'warrior_pants_g1', 'Squire Pants', 'WARRIOR', 'PANTS', 1),
    (350, 'warrior_boots_g0', 'Leather Boots', 'WARRIOR', 'BOOTS', 0),
    (351, 'warrior_boots_g1', 'Squire Boots', 'WARRIOR', 'BOOTS', 1),
    (361, 'warrior_weapon_g1', 'Squire Sword', 'WARRIOR', 'WEAPON', 1),
    (411, 'medic_helm_g1', 'Healer Helm', 'MEDIC', 'HELM', 1),
    (420, 'medic_armor_g0', 'Leather Tunic', 'MEDIC', 'ARMOR', 0),
    (421, 'medic_armor_g1', 'Healer Armor', 'MEDIC', 'ARMOR', 1),
    (430, 'medic_gloves_g0', 'Leather Gloves', 'MEDIC', 'GLOVES', 0),
    (431, 'medic_gloves_g1', 'Healer Gloves', 'MEDIC', 'GLOVES', 1),
    (440, 'medic_pants_g0', 'Leather Trousers', 'MEDIC', 'PANTS', 0),
    (441, 'medic_pants_g1', 'Healer Pants', 'MEDIC', 'PANTS', 1),
    (450, 'medic_boots_g0', 'Leather Boots', 'MEDIC', 'BOOTS', 0),
    (451, 'medic_boots_g1', 'Healer Boots', 'MEDIC', 'BOOTS', 1),
    (461, 'medic_weapon_g1', 'Healer Wand', 'MEDIC', 'WEAPON', 1);
