# Accounts, login and heroes

## Player flow (login and hero select built for debugging; server select is not)

1. Login
2. Server select
3. Hero select: up to 5 heroes per account
4. Enter the world on the hero's saved map and tile

## Heroes and maps (built)

- **Up to 5 heroes per account.** The database enforces it: five numbered slots, one hero per slot.
- Classes: Rifle, Mage, Warrior, Medic.
- A hero has a **level**, starting at 1. Nothing raises it yet; the admin page can set it.
- **Home maps (the idea, not enforced):** Warrior and Medic start in LandCity, Rifle and Mage in UnderwaterCity.
- A hero always has a map and a tile (`tile_x`, `tile_y`, 0-255 each). Tile rules: [../movement/README.md](../../game-mechanics/movement/README.md).
- Usernames and hero names are unique; capital letters make no difference.
- Passwords are stored only as a BCrypt hash.

| Map id | Name |
|---|---|
| 1 | LandCity |
| 2 | UnderwaterCity |
| 3 | Dungeon |

The ids will be sent over the network. Never reuse or renumber them.

## One login at a time (built)

**Rule: an account has at most one active session at any moment (linearizable).** Two logins at the same instant can never both be active.

How it works with one server:

1. One world thread owns all sessions, so two logins can never both be active.
2. The new login replaces the old one. The old position is saved before the new session loads (one database thread).
3. Switching between UDP and TCP is the **same** session, not a new login.
4. **Online** is kept in memory only; the admin page shows it. With more than one server, the database has to become the judge.

## Open points

- A second login now replaces the first, so a crashed phone does not lock the player out. Change it to refuse the second?
- Are heroes separate per server, so 5 on each, or shared by all servers?
