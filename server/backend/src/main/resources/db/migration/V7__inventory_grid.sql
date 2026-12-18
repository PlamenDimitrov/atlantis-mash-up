-- Where an item lies in the hero's inventory grid (16 wide, 40 high): the top left cell it covers.
-- A worn item (equipped) is in no cell, as in MU.
ALTER TABLE hero_item ADD COLUMN x smallint CHECK (x BETWEEN 0 AND 15);
ALTER TABLE hero_item ADD COLUMN y smallint CHECK (y BETWEEN 0 AND 39);
