-- A rare copy of an item: the same type and model, with twice the damage and armor. Only grade 1 can be rare; elites and
-- bosses drop them, and they are sold in a city (safe zone) for gold.
ALTER TABLE item_instance ADD COLUMN rare boolean NOT NULL DEFAULT false;
