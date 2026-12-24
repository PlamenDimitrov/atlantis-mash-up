-- The Under-Labyrinth on the whole square: one place for each monster, the last elite twice, the last mob three times (build_under_labyrinth.py).
DELETE FROM mob_spot WHERE mob_id BETWEEN 30 AND 47;
INSERT INTO mob_spot (mob_id, x, y, radius, count) VALUES
    (30, 189, 229, 4, 6),
    (36, 147, 189, 1, 1),
    (31, 107, 229, 4, 7),
    (37, 65, 189, 1, 1),
    (32, 65, 147, 4, 6),
    (38, 25, 107, 1, 1),
    (39, 189, 107, 1, 1),
    (33, 229, 147, 4, 7),
    (34, 229, 65, 4, 6),
    (40, 147, 65, 1, 1),
    (41, 189, 25, 1, 1),
    (35, 107, 65, 4, 7),
    (43, 65, 107, 1, 1),
    (42, 65, 65, 1, 1),
    (35, 25, 65, 4, 6),
    (43, 107, 25, 1, 1),
    (35, 65, 25, 4, 7),
    (44, 25, 229, 1, 1),
    (45, 127, 127, 1, 1),
    (46, 229, 25, 1, 1),
    (47, 25, 25, 1, 1);
