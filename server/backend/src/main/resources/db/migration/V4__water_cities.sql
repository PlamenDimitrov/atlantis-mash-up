-- The underwater city is WaterCity1; WaterCity2 is the second part (bosses and golden monsters).
UPDATE game_map SET name = 'WaterCity1' WHERE id = 2;
INSERT INTO game_map (id, name) VALUES (4, 'WaterCity2');
