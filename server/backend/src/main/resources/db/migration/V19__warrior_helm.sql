-- The warrior gets the helm the other classes already have.
INSERT INTO item (id, code, name, description, hero_class, slot, grade, width, height, dmg, armor)
    SELECT 311, 'warrior_helm_g1', 'Squire Helm', '', 'WARRIOR', 'HELM', 1, width, height, 0, 6 FROM item WHERE id = 211;
