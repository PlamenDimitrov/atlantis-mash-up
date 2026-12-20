-- Heroes were dying too fast against the monsters: 1500 health instead of 300. Heroes the admin changed by hand keep theirs.
ALTER TABLE hero ALTER COLUMN max_hp SET DEFAULT 1500;
ALTER TABLE hero ALTER COLUMN hp SET DEFAULT 1500;
UPDATE hero SET max_hp = 1500, hp = 1500 WHERE max_hp = 300;
