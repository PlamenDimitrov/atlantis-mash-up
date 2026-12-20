ALTER TABLE item_instance ADD COLUMN stored boolean NOT NULL DEFAULT false;
ALTER TABLE item_instance DROP CONSTRAINT item_instance_place;
ALTER TABLE item_instance ADD CONSTRAINT item_instance_place CHECK (
    ((equipped OR stored) AND NOT (equipped AND stored) AND x IS NULL AND y IS NULL)
    OR (NOT equipped AND NOT stored AND x IS NOT NULL AND y IS NOT NULL));
