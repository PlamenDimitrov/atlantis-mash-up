-- The Warrior may wear a second sword in the shield's place: the same item, marked as worn in the second hand.
ALTER TABLE item_instance ADD COLUMN second_hand boolean NOT NULL DEFAULT false;
ALTER TABLE item_instance ADD CONSTRAINT item_instance_second_hand CHECK (equipped OR NOT second_hand);
