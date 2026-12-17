# Accounts, login and heroes

## Player flow (decided, not built)

1. Login
2. Server select
3. Hero select: up to 5 heroes per account
4. Enter the world on the hero's saved map and tile

## Heroes and maps (built)

- **Up to 5 heroes per account.** The database enforces it: five numbered slots, one hero per slot.
- Classes: Rifle, Mage, Warrior, Medic.
- A hero always has a map and a tile (`tile_x`, `tile_y`, 0-255 each). Tile rules: [../movement/README.md](../movement/README.md).
- Usernames and hero names are unique; capital letters make no difference.
- Passwords are stored only as a BCrypt hash.

| Map id | Name |
|---|---|
| 1 | LandCity |
| 2 | UnderwaterCity |
| 3 | Dungeon |

The ids will be sent over the network. Never reuse or renumber them.

## One login at a time (decided, not built)

**Rule: an account has at most one active session at any moment (linearizable).** Two logins at the same instant can never both be active.

Proposed way:

1. PostgreSQL is the single judge. A login locks the account row and raises its session number in one transaction.
2. Every save of hero data checks that session number, so an old session cannot overwrite newer data.
3. The new session enters the world only after the old one has left it and its last state is saved.
4. Switching between UDP and TCP is the **same** session, not a new login.

## Open points

- A second login: kick the first one (proposed, so a crashed phone does not lock the player out) or refuse the second?
- Are heroes separate per server, so 5 on each, or shared by all servers?
- Moving a hero from the admin page while it is online: must go through the map loop once that exists.
