-- Land City moved from the middle of the map to its south-east corner: heroes standing in it move with it.
UPDATE hero SET tile_x = tile_x + 80, tile_y = tile_y - 65 WHERE map_id = 1 AND tile_x BETWEEN 84 AND 171 AND tile_y BETWEEN 72 AND 154;
