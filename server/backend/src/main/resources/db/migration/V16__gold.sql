-- Gold: each hero's purse, and the most one kill of a monster can drop (a drop is a random 0 to gold_max).
ALTER TABLE hero ADD COLUMN gold bigint NOT NULL DEFAULT 0 CHECK (gold BETWEEN 0 AND 4000000000);
ALTER TABLE mob ADD COLUMN gold_max integer NOT NULL DEFAULT 0 CHECK (gold_max BETWEEN 0 AND 1000000);
-- a first guess: three gold a level
UPDATE mob SET gold_max = level * 3;
