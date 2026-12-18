-- A bot is a hero that belongs to no account, and so sits in no slot.
ALTER TABLE hero ALTER COLUMN account_id DROP NOT NULL;
ALTER TABLE hero ALTER COLUMN slot DROP NOT NULL;
ALTER TABLE hero ADD CONSTRAINT hero_bot_check CHECK ((account_id IS NULL) = (slot IS NULL));
