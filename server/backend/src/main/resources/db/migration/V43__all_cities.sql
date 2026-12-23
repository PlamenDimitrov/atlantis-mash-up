-- Every city of the story (architecture/blueprint/story.md) is on the map list, also those without land yet (no walk map).
ALTER TABLE game_map ADD COLUMN first_level smallint NOT NULL DEFAULT 0;   -- the levels of a map run from here to 100 more
UPDATE game_map SET name = 'Land City' WHERE id = 1;
UPDATE game_map SET name = 'Water City' WHERE id = 2;
UPDATE game_map SET name = 'The Under-Labyrinth', first_level = 100 WHERE id = 3;
UPDATE game_map SET name = 'Port Mercy', first_level = 500 WHERE id = 4;
INSERT INTO game_map (id, name, first_level) VALUES
    (5, 'Cinder Forum', 200), (6, 'Ravnsfjord', 300), (7, 'Hinokawa', 400), (8, 'Meridian', 600);
