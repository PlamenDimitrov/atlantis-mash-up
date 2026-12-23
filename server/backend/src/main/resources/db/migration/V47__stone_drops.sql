-- Upgrade stones a hero got from monsters on stone_day (UTC); ItemService.STONES_A_DAY is the most.
ALTER TABLE hero ADD COLUMN stone_day date NOT NULL DEFAULT '2000-01-01';
ALTER TABLE hero ADD COLUMN stone_count smallint NOT NULL DEFAULT 0;
