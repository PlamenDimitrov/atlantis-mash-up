-- The Medic carries no shield: her second hand holds the stick of an Attack Drone, which shoots on its own.
-- The item keeps its id and code, so shields already owned are drones now.
UPDATE item SET name = 'Attack Drone',
                description = 'A stick with a button. Calls a drone that flies around you and shoots at your target.',
                armor = 0, image = NULL, thumb = NULL, image_at = NULL
WHERE code = 'medic_offhand_g1';
