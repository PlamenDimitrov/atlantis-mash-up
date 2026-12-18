-- Every item a hero owns is its own thing with its own id (an "instance" of an item type from the item table).
-- It has an owner, and either a top left cell in the owner's 16 x 40 inventory grid or it is worn (no cell).
-- Potions are one instance with a quantity. Grade 0 items (basic clothes) are never owned: every hero wears them.
CREATE TABLE item_instance (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    item_id    smallint    NOT NULL REFERENCES item (id),
    hero_id    bigint      NOT NULL REFERENCES hero (id) ON DELETE CASCADE,
    quantity   smallint    NOT NULL DEFAULT 1 CHECK (quantity BETWEEN 1 AND 999),
    equipped   boolean     NOT NULL DEFAULT false,
    x          smallint CHECK (x BETWEEN 0 AND 15),
    y          smallint CHECK (y BETWEEN 0 AND 39),
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT item_instance_place CHECK (
        (equipped AND x IS NULL AND y IS NULL) OR (NOT equipped AND x IS NOT NULL AND y IS NOT NULL))
);
CREATE INDEX item_instance_hero ON item_instance (hero_id);

INSERT INTO item_instance (item_id, hero_id, quantity, equipped, x, y)
SELECT h.item_id, h.hero_id, h.quantity, h.equipped,
       CASE WHEN h.equipped THEN NULL ELSE coalesce(h.x, 0) END,
       CASE WHEN h.equipped THEN NULL ELSE coalesce(h.y, 0) END
FROM hero_item h JOIN item i ON i.id = h.item_id
WHERE i.grade > 0
ORDER BY h.hero_id, h.item_id;

DROP TABLE hero_item;
