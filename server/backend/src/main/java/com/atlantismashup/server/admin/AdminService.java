package com.atlantismashup.server.admin;

import static org.springframework.http.HttpStatus.BAD_REQUEST;
import static org.springframework.http.HttpStatus.CONFLICT;
import static org.springframework.http.HttpStatus.NOT_FOUND;

import com.atlantismashup.server.admin.AdminModel.GameMap;
import com.atlantismashup.server.admin.AdminModel.NewBots;
import com.atlantismashup.server.admin.AdminModel.Hero;
import com.atlantismashup.server.admin.AdminModel.HeroClass;
import com.atlantismashup.server.admin.AdminModel.NewHero;
import com.atlantismashup.server.admin.AdminModel.NewUser;
import com.atlantismashup.server.admin.AdminModel.Position;
import com.atlantismashup.server.admin.AdminModel.User;
import com.atlantismashup.server.game.World;
import java.nio.charset.StandardCharsets;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
class AdminService {

    private record AccountRow(long id, String username, Instant createdAt) {}

    private final JdbcClient db;
    private final BCryptPasswordEncoder passwords = new BCryptPasswordEncoder(12);

    private final World world;

    AdminService(JdbcClient db, World world) {
        this.db = db;
        this.world = world;
    }

    List<GameMap> maps() {
        return db.sql("SELECT id, name, first_level FROM game_map ORDER BY first_level, id")
                .query((rs, n) -> new GameMap(rs.getInt("id"), rs.getString("name"), rs.getInt("first_level"), world.spawnOf(rs.getInt("id")) != null)).list();
    }

    @Transactional(readOnly = true)
    public List<User> users() {
        Map<Long, List<Hero>> heroes = db.sql("SELECT * FROM hero WHERE account_id IS NOT NULL ORDER BY slot")
                .query(AdminService::hero).list().stream().map(this::live).collect(Collectors.groupingBy(Hero::accountId));
        return db.sql("SELECT id, username, created_at FROM account ORDER BY lower(username)")
                .query((rs, n) -> new AccountRow(rs.getLong("id"), rs.getString("username"),
                        rs.getTimestamp("created_at").toInstant()))
                .list().stream()
                .map(a -> new User(a.id(), a.username(), a.createdAt(), heroes.getOrDefault(a.id(), List.of())))
                .toList();
    }

    long addUser(NewUser user) {
        // BCrypt reads at most 72 bytes; letters outside English take more than one byte each.
        if (user.password().getBytes(StandardCharsets.UTF_8).length > 72) {
            throw new ResponseStatusException(BAD_REQUEST, "Password is too long");
        }
        try {
            return db.sql("INSERT INTO account (username, password_hash) VALUES (?, ?) RETURNING id")
                    .params(user.username(), passwords.encode(user.password()))
                    .query(Long.class).single();
        } catch (DuplicateKeyException e) {
            throw new ResponseStatusException(CONFLICT, "Username " + user.username() + " is already taken");
        }
    }

    void deleteUser(long id) {
        require(db.sql("DELETE FROM account WHERE id = ?").param(id).update(), "User");
        world.kickAccount(id);
    }

    /** A new name, and a new password only when one was typed. */
    void editUser(long id, AdminModel.UserEdit edit) {
        String hash = null;
        String password = edit.password();
        if (password != null && !password.isEmpty()) {
            if (password.length() < 4 || password.getBytes(StandardCharsets.UTF_8).length > 72) {
                throw new ResponseStatusException(BAD_REQUEST, "Password must be 4-64 characters");
            }
            hash = passwords.encode(password);
        }
        try {
            require(db.sql("UPDATE account SET username = ?, password_hash = coalesce(?, password_hash) WHERE id = ?")
                    .params(edit.username(), hash, id).update(), "User");
        } catch (DuplicateKeyException e) {
            throw new ResponseStatusException(CONFLICT, "User name " + edit.username() + " is already taken");
        }
    }

    @Transactional
    public Hero addHero(long accountId, NewHero hero) {
        requireMap(hero.mapId());
        // Locking the account row makes two adds at the same moment take turns.
        db.sql("SELECT id FROM account WHERE id = ? FOR UPDATE").param(accountId).query(Long.class).optional()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "User not found"));
        List<Integer> used = db.sql("SELECT slot FROM hero WHERE account_id = ?").param(accountId)
                .query(Integer.class).list();
        int slot = IntStream.rangeClosed(1, AdminModel.MAX_HEROES).filter(s -> !used.contains(s)).findFirst()
                .orElseThrow(() -> new ResponseStatusException(CONFLICT,
                        "This user already has " + AdminModel.MAX_HEROES + " characters"));
        try {
            return db.sql("""
                    INSERT INTO hero (account_id, slot, name, hero_class, map_id, tile_x, tile_y, level)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING *""")
                    .params(accountId, slot, hero.name(), hero.heroClass().name(),
                            hero.mapId(), hero.tileX(), hero.tileY(),
                            hero.level() == null ? 1 : hero.level())
                    .query(AdminService::hero).single();
        } catch (DuplicateKeyException e) {
            throw new ResponseStatusException(CONFLICT, "Character name " + hero.name() + " is already taken");
        }
    }

    void moveHero(long id, Position to) {
        requireMap(to.mapId());
        require(db.sql("UPDATE hero SET map_id = ?, tile_x = ?, tile_y = ?, level = coalesce(?, level) WHERE id = ?")
                .params(to.mapId(), to.tileX(), to.tileY(), to.level(), id).update(), "Character");
        world.teleport(id, to.mapId(), to.tileX(), to.tileY());
        rowCacheAt = 0;    // or an offline hero would seem to jump back for a while
    }

    /** Level, health and mana. Health and mana cannot be above their maximum. */
    void setStats(long id, AdminModel.Stats stats) {
        if (stats.hp() > stats.maxHp() || stats.mana() > stats.maxMana()) {
            throw new ResponseStatusException(BAD_REQUEST, "Health and mana cannot be above their maximum");
        }
        require(db.sql("UPDATE hero SET level = coalesce(?, level), max_hp = ?, hp = ?, max_mana = ?, mana = ?, "
                        + "strength = coalesce(?, strength), agility = coalesce(?, agility), energy = coalesce(?, energy), "
                        + "double_chance = coalesce(?, double_chance), true_strike_chance = coalesce(?, true_strike_chance), "
                        + "fatal_chance = coalesce(?, fatal_chance) WHERE id = ?")
                .params(stats.level(), stats.maxHp(), stats.hp(), stats.maxMana(), stats.mana(),
                        stats.strength(), stats.agility(), stats.energy(),
                        hundredths(stats.doubleChance()), hundredths(stats.trueStrikeChance()), hundredths(stats.fatalChance()), id).update(), "Character");
        world.reloadHero(id);
    }

    private static Integer hundredths(Double percent) {
        return percent == null ? null : (int) Math.round(percent * 100);
    }

    List<AdminModel.Mob> mobs() {
        Map<Integer, Long> alive = world.mobs().stream().filter(World.MobLive::alive)
                .collect(Collectors.groupingBy(World.MobLive::typeId, Collectors.counting()));
        return db.sql("SELECT * FROM mob ORDER BY id").query((rs, n) -> new AdminModel.Mob(rs.getInt("id"), rs.getString("code"),
                rs.getString("name"), rs.getString("region"), rs.getInt("level"), rs.getInt("max_hp"), rs.getInt("armor"),
                rs.getInt("dmg_min"), rs.getInt("dmg_max"), rs.getInt("hit_chance"), rs.getInt("attack_speed"), rs.getInt("attack_range"), rs.getInt("map_id"),
                rs.getInt("spawn_x"), rs.getInt("spawn_y"), rs.getInt("spawn_radius"), rs.getInt("spawn_count"),
                rs.getInt("respawn_seconds"), rs.getInt("gold_max"), rs.getInt("exp_reward"), rs.getInt("tier"), alive.getOrDefault(rs.getInt("id"), 0L).intValue())).list();
    }

    /** Everything standing on the maps right now: players, bots, other heroes where they were left, and monsters. */
    AdminModel.WorldView worldView(Integer onlyMap) {
        List<Row> rows = heroRows();
        List<AdminModel.Figure> heroes = rows.stream().map(r -> {
            World.Live on = world.online().get(r.id());
            World.Live bot = world.bots().get(r.id());
            if (on != null) {
                return new AdminModel.Figure(r.id(), r.name(), r.heroClass(), on.mapId(), on.x(), on.y(), "ONLINE");
            }
            if (bot != null) {
                return new AdminModel.Figure(r.id(), r.name(), r.heroClass(), bot.mapId(), bot.x(), bot.y(), "BOT");
            }
            return new AdminModel.Figure(r.id(), r.name(), r.heroClass(), r.mapId(), r.x(), r.y(), "OFFLINE");
        }).filter(f -> onlyMap == null || f.mapId() == onlyMap || !"BOT".equals(f.kind())).toList();   // players from every map
        List<AdminModel.MobFigure> mobs = world.mobs().stream().filter(m -> onlyMap == null || m.mapId() == onlyMap).map(m -> new AdminModel.MobFigure(m.id(), m.typeId(), m.mapId(),
                m.x(), m.y(), m.hp(), m.maxHp(), m.alive())).toList();
        return new AdminModel.WorldView(heroes, mobs, world.spots().stream().filter(p -> onlyMap == null || p.mapId() == onlyMap).toList());
    }

    private record Row(long id, String name, HeroClass heroClass, int mapId, int x, int y) {}

    private volatile List<Row> rowCache = List.of();
    private volatile long rowCacheAt;

    /** Every hero's name and saved place. Read at most every 10 seconds: the live places come from memory. */
    private List<Row> heroRows() {
        if (System.currentTimeMillis() - rowCacheAt > 10_000) {
            rowCache = db.sql("SELECT id, name, hero_class, map_id, tile_x, tile_y FROM hero")
                    .query((rs, n) -> new Row(rs.getLong("id"), rs.getString("name"), HeroClass.valueOf(rs.getString("hero_class")),
                            rs.getInt("map_id"), rs.getInt("tile_x"), rs.getInt("tile_y"))).list();
            rowCacheAt = System.currentTimeMillis();
        }
        return rowCache;
    }

    /**
     * Makes the hero as new: level 1, no experience, starting attributes, health and mana, no gold, no items (all
     * instances, worn and stored), the class's first skill, the quest line from the start, back at the spawn of
     * its starting city.
     */
    @Transactional
    void resetHero(long id) {
        db.sql("SELECT id FROM hero WHERE id = ? FOR UPDATE").param(id).query(Long.class).optional()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "Character not found"));
        String heroClass = db.sql("SELECT hero_class FROM hero WHERE id = ?").param(id).query(String.class).single();
        int home = AdminModel.HeroClass.valueOf(heroClass).home();
        int[] spawn = world.spawnOf(home);
        db.sql("""
                UPDATE hero SET level = 1, exp = 0, gold = 0, max_hp = 1500, hp = 1500, max_mana = 300, mana = 300,
                    double_chance = 0, true_strike_chance = 0, fatal_chance = 0,
                    strength = CASE hero_class WHEN 'WARRIOR' THEN 70 ELSE 50 END,
                    agility = CASE hero_class WHEN 'RIFLE' THEN 70 ELSE 50 END,
                    energy = CASE WHEN hero_class IN ('MAGE', 'MEDIC') THEN 70 ELSE 50 END,
                    map_id = ?, tile_x = ?, tile_y = ? WHERE id = ?""")
                .params(home, spawn == null ? 100 : spawn[0], spawn == null ? 100 : spawn[1], id).update();
        db.sql("DELETE FROM item_instance WHERE hero_id = ?").param(id).update();
        db.sql("DELETE FROM hero_quest WHERE hero_id = ?").param(id).update();
        db.sql("DELETE FROM hero_skill WHERE hero_id = ?").param(id).update();
        db.sql("""
                INSERT INTO hero_skill (hero_id, skill_id, rank)
                SELECT id, CASE hero_class WHEN 'RIFLE' THEN 0 WHEN 'MAGE' THEN 1 WHEN 'MEDIC' THEN 2 ELSE 4 END, 1
                FROM hero WHERE id = ?""").param(id).update();
        // A hero in the world is let go, so it comes back with the new state (and the new quest line) at its next login.
        world.kickHero(id);
        rowCacheAt = 0;
    }

    /** The stones monsters gave today are forgotten: the hero can get the full number again. */
    void resetStones(long id) {
        require(db.sql("UPDATE hero SET stone_count = 0 WHERE id = ?").param(id).update(), "Character");
    }

    void deleteHero(long id) {
        require(db.sql("DELETE FROM hero WHERE id = ?").param(id).update(), "Character");
        world.kickHero(id);
    }

    /** Bots are heroes without an account. Their place is the live one while they wander. */
    List<Hero> bots() {
        return db.sql("SELECT * FROM hero WHERE account_id IS NULL ORDER BY id").query(AdminService::hero).list()
                .stream().map(h -> {
                    World.Live at = world.bots().get(h.id());
                    return at == null ? h : new Hero(h.id(), 0, 0, h.name(), h.heroClass(), at.mapId(), at.x(), at.y(),
                            h.level(), h.hp(), h.maxHp(), h.mana(), h.maxMana(),
                            h.strength(), h.agility(), h.energy(), null, h.stonesToday(), h.stonesADay(),
                            h.doubleChance(), h.trueStrikeChance(), h.fatalChance());
                }).toList();
    }

    @Transactional
    public int addBots(NewBots wanted) {
        if (wanted.mapId() != null) {
            requireMap(wanted.mapId());
        }
        long existing = db.sql("SELECT count(*) FROM hero WHERE account_id IS NULL").query(Long.class).single();
        if (existing + wanted.count() > AdminModel.MAX_BOTS) {
            throw new ResponseStatusException(CONFLICT,
                    "At most " + AdminModel.MAX_BOTS + " bots; there are " + existing);
        }
        long number = db.sql("SELECT coalesce(max(id), 0) FROM hero").query(Long.class).single();
        int made = 0;
        for (int tries = 0; made < wanted.count() && tries < wanted.count() * 3; tries++) {
            BotFactory.Bot bot = BotFactory.random(wanted.mapId(), ++number);
            made += db.sql("""
                    INSERT INTO hero (name, hero_class, map_id, tile_x, tile_y, level)
                    VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING""")
                    .params(bot.name(), bot.heroClass().name(), bot.mapId(), bot.tileX(), bot.tileY(), bot.level())
                    .update();
        }
        return made;
    }

    int deleteBots(List<Long> ids) {
        return db.sql("DELETE FROM hero WHERE account_id IS NULL AND id IN (:ids)").param("ids", ids).update();
    }

    int deleteAllBots() {
        return db.sql("DELETE FROM hero WHERE account_id IS NULL").update();
    }

    private void requireMap(int mapId) {
        GameMap map = maps().stream().filter(m -> m.id() == mapId).findFirst()
                .orElseThrow(() -> new ResponseStatusException(BAD_REQUEST, "Unknown map " + mapId));
        if (!map.land()) {
            throw new ResponseStatusException(BAD_REQUEST, map.name() + " has no land yet");
        }
    }

    private static void require(int changedRows, String what) {
        if (changedRows == 0) {
            throw new ResponseStatusException(NOT_FOUND, what + " not found");
        }
    }

    private static Hero hero(ResultSet rs, int row) throws SQLException {
        return new Hero(rs.getLong("id"), rs.getLong("account_id"), rs.getInt("slot"), rs.getString("name"),
                HeroClass.valueOf(rs.getString("hero_class")),
                rs.getInt("map_id"), rs.getInt("tile_x"), rs.getInt("tile_y"), rs.getInt("level"),
                rs.getInt("hp"), rs.getInt("max_hp"), rs.getInt("mana"), rs.getInt("max_mana"),
                rs.getInt("strength"), rs.getInt("agility"), rs.getInt("energy"), null,
                rs.getObject("stone_day", java.time.LocalDate.class).equals(java.time.LocalDate.now(java.time.ZoneOffset.UTC)) ? rs.getInt("stone_count") : 0,
                ItemService.STONES_A_DAY, rs.getInt("double_chance") / 100.0, rs.getInt("true_strike_chance") / 100.0,
                rs.getInt("fatal_chance") / 100.0);
    }

    /** A hero in the world is newer in memory than in the database. */
    private Hero live(Hero h) {
        World.Live live = world.online().get(h.id());
        return live == null ? h : new Hero(h.id(), h.accountId(), h.slot(), h.name(), h.heroClass(),
                live.mapId(), live.x(), live.y(), h.level(), h.hp(), h.maxHp(), h.mana(), h.maxMana(),
                h.strength(), h.agility(), h.energy(), live.transport(), h.stonesToday(), h.stonesADay(),
                            h.doubleChance(), h.trueStrikeChance(), h.fatalChance());
    }
}
