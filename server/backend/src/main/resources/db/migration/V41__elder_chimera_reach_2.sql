-- The Elder Chimera is so big that its head covered the hero it bit from the next tile: it now strikes from two tiles away.
UPDATE mob SET attack_range = 2 WHERE id = 14;
