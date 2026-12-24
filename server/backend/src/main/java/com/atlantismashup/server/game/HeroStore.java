package com.atlantismashup.server.game;

import jakarta.annotation.PreDestroy;
import java.math.BigDecimal;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

/**
 * The only door between the world and the database. One thread, so a save queued before a load is
 * always finished before that load reads.
 */
@Component
class HeroStore {

    record StoredHero(long id, long accountId, int slot, String name, String heroClass, int mapId, int x, int y,
            int level, long hp, long maxHp, long mana, long maxMana,
            int dmgMin, int dmgMax, int hitChance, int armor, double attackSpeed, int attackRange,
            long gear, long gold, int rare, int offhandPlus,
            int doubleChance, int trueStrikeChance, int fatalChance) {}

    /** A kind of monster and where it spawns (the mob table). */
    record MobType(int id, String code, String name, int level, int maxHp, int armor, int magicArmor, int dmgMin, int dmgMax, int hitChance,
            int attackSpeed, int attackRange, int mapId, int spawnX, int spawnY, int spawnRadius, int spawnCount, int respawnSeconds,
            int goldMax, int expReward, int tier) {}

    /** Level, the experience within it and the attributes (0 strength, 1 agility, 2 energy). */
    record Progress(int level, long exp, int strength, int agility, int energy) {
        static final int MAX_LEVEL = 750, POINTS_PER_LEVEL = 5, START_SUM = 170;

        /** What this level needs: 1000 for the first, then 1.2 times the one before, at most 4 billion. */
        static long needed(int level) {
            long need = 1000;
            for (int i = 1; i < level; i++) {
                need = Math.min(Math.round(need * 1.2), 4_000_000_000L);
            }
            return need;
        }

        int points() {
            return Math.max(0, POINTS_PER_LEVEL * (level - 1) + START_SUM - strength - agility - energy);
        }
    }

    /** x and y are 255 while the item is worn (it lies in no cell). */
    record StoredItem(long id, int itemId, int x, int y, int quantity, boolean equipped, boolean rare, boolean secondHand, int plus, int fails) {}

    /** One quest of a class's line. */
    record Quest(String heroClass, int step, String title, String description, String kind, Integer mobId, int need,
            int mapId, int visitX, int visitY, int rewardGold, int rewardExp, boolean rewardRareWeapon,
            String mobName, String region, int targetX, int targetY, int minLevel) {}

    /** A map on the teleport list and the level a hero needs to go there. */
    record TeleportMap(int id, int level) {}

    List<TeleportMap> teleports() {
        return db.sql("SELECT id, teleport_level AS level FROM game_map WHERE teleport_level IS NOT NULL ORDER BY id")
                .query(TeleportMap.class).list();
    }

    /** Where a hero is in its line. */
    record QuestState(int step, boolean accepted, int progress) {}

    record Account(long id, String passwordHash) {}

    /** A skill a hero has learned, with the numbers of its rank. Ranges are hundredths of a tile. */
    record LearnedSkill(int skillId, String code, int rank, int cooldownMs, BigDecimal damageMultiplier,
            int castRangeCentitiles, int effectRadiusCentitiles, int bounces, int bouncePercent, boolean passive,
            int branch, int spot, boolean starting, String effect, double effectValue) {}

    private static final Logger log = LoggerFactory.getLogger(HeroStore.class);
    /**
     * A hero with what its worn items and attributes add. Items: damage, armor, and the grade seen in each place (4 bits a
     * place; bit 28: the second hand holds a second weapon). Attribute points above the starting value: +1 damage for each of the class's own attribute (warrior strength,
     * rifle agility, mage and medic energy); agility also gives every hero 1 armor per 10 and 0.5 attack speed per 5.
     * No health or mana.
     */
    private static final String SELECT = """
            SELECT id, coalesce(account_id, 0) AS account_id, coalesce(slot, 0) AS slot, name, hero_class, map_id,
                   tile_x AS x, tile_y AS y, level, hp, max_hp, mana, max_mana, dmg_min + w.more_dmg + a.dmg AS dmg_min,
                   dmg_max + w.more_dmg + a.dmg AS dmg_max, hit_chance,
                   round((armor + w.more_armor + a.agility / 10) * (100 + w.armor_percent) / 100.0)::int AS armor,
                   (attack_speed + (a.agility / 5) * 0.5)::float8 AS attack_speed, attack_range, w.gear, gold, w.rare, w.offhand_plus,
                   double_chance, true_strike_chance, fatal_chance
            FROM hero h CROSS JOIN LATERAL (
                SELECT coalesce(sum(p.dmg * p.times * (100 + p.set_bonus)) / 2000, 0)::int AS more_dmg,
                       coalesce(sum(p.armor * p.times * (100 + p.set_bonus)) / 2000, 0)::int AS more_armor,
                       -- the rare option of a shield: 3 % more of all armor
                       CASE WHEN bool_or(p.shield AND p.rare) THEN 3 ELSE 0 END AS armor_percent,
                       coalesce(max(p.plus) FILTER (WHERE p.slot = 'OFFHAND'), 0)::int AS offhand_plus,
                       coalesce(bit_or(p.rare::int << (array_position(
                           ARRAY['HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS', 'WEAPON', 'OFFHAND'], p.slot) - 1)), 0) AS rare,
                       coalesce(bit_or(p.grade::bigint << (4 * (array_position(
                           ARRAY['HELM', 'ARMOR', 'GLOVES', 'PANTS', 'BOOTS', 'WEAPON', 'OFFHAND'], p.slot) - 1))), 0)
                           | CASE WHEN bool_or(p.second_hand) THEN 1::bigint << 28 ELSE 0 END AS gear
                FROM (SELECT n.rare, n.plus, i.dmg, i.armor, i.grade, n.second_hand, i.slot = 'OFFHAND' AND i.armor > 0 AS shield,
                             CASE WHEN n.second_hand THEN 'OFFHAND' ELSE i.slot END AS slot,      -- the Warrior's second sword
                             CASE WHEN n.rare THEN 30 ELSE 20 END + n.plus AS times,      -- in twentieths: a rare piece half as much again, each upgrade level 5 % of the base
                             -- a set is the pieces worn of one grade: a pair gives a bonus on all of them, more with more pieces
                             CASE count(*) OVER (PARTITION BY i.grade) WHEN 1 THEN 0 WHEN 2 THEN 30 WHEN 3 THEN 35 WHEN 4 THEN 40
                                  WHEN 5 THEN 45 WHEN 6 THEN 50 ELSE 60 END AS set_bonus
                      FROM item_instance n JOIN item i ON i.id = n.item_id WHERE n.hero_id = h.id AND n.equipped) p) w
            CROSS JOIN LATERAL (
                SELECT greatest(CASE h.hero_class WHEN 'WARRIOR' THEN h.strength - 70 WHEN 'RIFLE' THEN h.agility - 70
                                ELSE h.energy - 70 END, 0) AS dmg,
                       greatest(h.agility - CASE h.hero_class WHEN 'RIFLE' THEN 70 ELSE 50 END, 0) AS agility) a
            """;

    private final JdbcClient db;
    private final ExecutorService thread = Executors.newSingleThreadExecutor(r -> new Thread(r, "hero-store"));

    HeroStore(JdbcClient db) {
        this.db = db;
    }

    Account account(String username) {
        return db.sql("SELECT id, password_hash FROM account WHERE lower(username) = lower(?)").param(username)
                .query((rs, n) -> new Account(rs.getLong(1), rs.getString(2))).optional().orElse(null);
    }

    List<StoredHero> heroes(long accountId) {
        return db.sql(SELECT + "WHERE account_id = ? ORDER BY slot").param(accountId).query(StoredHero.class).list();
    }

    CompletableFuture<StoredHero> load(long heroId) {
        return CompletableFuture.supplyAsync(
                () -> db.sql(SELECT + "WHERE id = ?").param(heroId).query(StoredHero.class).optional().orElse(null),
                thread);
    }

    /** Runs a change to what a hero carries on the database thread, then reads the hero again. */
    CompletableFuture<StoredHero> change(long heroId, Runnable change) {
        return CompletableFuture.supplyAsync(() -> {
            change.run();
            return db.sql(SELECT + "WHERE id = ?").param(heroId).query(StoredHero.class).optional().orElse(null);
        }, thread);
    }

    CompletableFuture<List<LearnedSkill>> skills(long heroId) {
        return CompletableFuture.supplyAsync(() -> db.sql("""
                SELECT s.id AS skill_id, s.code, r.rank, r.cooldown_ms, r.damage_multiplier, r.cast_range_centitiles,
                       r.effect_radius_centitiles, r.bounces, r.bounce_percent, s.kind = 'PASSIVE' AS passive,
                       coalesce(s.branch, 0) AS branch, coalesce(s.spot, 0) AS spot, s.starting, coalesce(s.effect, '') AS effect,
                       r.effect_value::float8 AS effect_value
                FROM hero_skill h
                JOIN skill_definition s ON s.id = h.skill_id
                JOIN skill_rank r ON r.skill_id = h.skill_id AND r.rank = h.rank
                WHERE h.hero_id = ? ORDER BY s.id""").param(heroId).query(LearnedSkill.class).list(), thread);
    }

    /** What a hero carries, for the client's inventory window. */
    CompletableFuture<List<StoredItem>> inventory(long heroId) {
        return CompletableFuture.supplyAsync(() -> db.sql(
                "SELECT id, item_id, coalesce(x, 255) AS x, coalesce(y, 255) AS y, quantity, equipped, rare, second_hand, plus, plus_fails AS fails FROM item_instance WHERE hero_id = ? AND NOT stored ORDER BY id")
                .param(heroId).query(StoredItem.class).list(), thread);
    }

    <T> CompletableFuture<T> itemQuery(java.util.function.Supplier<T> query) {
        return CompletableFuture.supplyAsync(query, thread);
    }

    /** Every hero there is: they all stand in the world, whether someone is playing them or not. */
    CompletableFuture<List<StoredHero>> all() {
        return CompletableFuture.supplyAsync(() -> db.sql(SELECT).query(StoredHero.class).list(), thread);
    }

    /** What the passives of every hero add, by hero and effect. */
    java.util.Map<Long, java.util.Map<String, Double>> passives() {
        java.util.Map<Long, java.util.Map<String, Double>> all = new java.util.HashMap<>();
        db.sql("""
                SELECT h.hero_id, s.effect, sum(r.effect_value)::float8 AS value
                FROM hero_skill h
                JOIN skill_definition s ON s.id = h.skill_id
                JOIN skill_rank r ON r.skill_id = h.skill_id AND r.rank = h.rank
                WHERE coalesce(s.effect, '') <> '' GROUP BY h.hero_id, s.effect""")
                .query(rs -> {
                    all.computeIfAbsent(rs.getLong("hero_id"), id -> new java.util.HashMap<>()).put(rs.getString("effect"), rs.getDouble("value"));
                });
        return all;
    }

    List<Quest> quests() {
        return db.sql("""
                SELECT q.hero_class, q.step, q.title, q.description, q.kind, q.mob_id, q.need, q.map_id, q.visit_x, q.visit_y,
                       q.reward_gold, q.reward_exp, q.reward_rare_weapon, coalesce(m.name, '') AS mob_name,
                       coalesce(m.region, '') AS region,
                       (CASE WHEN q.kind = 'KILL' THEN m.spawn_x ELSE q.visit_x END)::int AS target_x,
                       (CASE WHEN q.kind = 'KILL' THEN m.spawn_y ELSE q.visit_y END)::int AS target_y, q.min_level
                FROM quest q LEFT JOIN mob m ON m.id = q.mob_id ORDER BY q.hero_class, q.step""").query(Quest.class).list();
    }

    CompletableFuture<QuestState> quest(long heroId) {
        return CompletableFuture.supplyAsync(() -> db.sql("SELECT step, accepted, progress FROM hero_quest WHERE hero_id = ?")
                .param(heroId).query(QuestState.class).optional().orElse(new QuestState(1, false, 0)), thread);
    }

    void saveQuest(long heroId, QuestState state) {
        thread.execute(() -> {
            try {
                db.sql("INSERT INTO hero_quest (hero_id, step, accepted, progress) VALUES (?, ?, ?, ?) "
                        + "ON CONFLICT (hero_id) DO UPDATE SET step = excluded.step, accepted = excluded.accepted, progress = excluded.progress")
                        .params(heroId, state.step(), state.accepted(), state.progress()).update();
            } catch (RuntimeException e) {
                log.error("Could not save the quest of hero {}", heroId, e);
            }
        });
    }

    List<MobType> mobTypes() {
        return db.sql("SELECT id, code, name, level, max_hp, armor, magic_armor, dmg_min, dmg_max, hit_chance, attack_speed, attack_range, map_id, spawn_x, spawn_y, "
                + "spawn_radius, spawn_count, respawn_seconds, gold_max, exp_reward, tier FROM mob ORDER BY id").query(MobType.class).list();
    }

    /** A monster's spell, see V51 for the units. effect is a World.Debuff number, shape 1 circle, 2 ring, 3 line, 4 cone. */
    record MobSpell(int id, int mobId, String name, String about, int shape, int size, int width, int castTiles, int warnMs, int cooldownMs,
            int damage, int effect, int effectMs, int effectValue, int belowHp) {}

    /** Every spell, a monster's own in their order. */
    List<MobSpell> mobSpells() {
        return db.sql("""
                SELECT id, mob_id, name, about, array_position(ARRAY['CIRCLE', 'RING', 'LINE', 'CONE'], shape) AS shape, size, width, cast_tiles,
                       warn_ms, cooldown_ms, damage, effect_ms, effect_value, below_hp,
                       array_position(ARRAY['NONE', 'POISON', 'BURN', 'BLEED', 'STUN', 'ROOT', 'SLOW', 'SUNDER'], effect) - 1 AS effect
                FROM mob_spell ORDER BY mob_id, place""").query(MobSpell.class).list();
    }

    /** One place where a kind of monster stands: the middle, how far around it, and how many at once. */
    record MobSpot(int mobId, int x, int y, int radius, int count) {}

    /** The places of every kind: its rows in mob_spot, or the one place in its own row when it has none there. */
    List<MobSpot> mobSpots() {
        return db.sql("SELECT mob_id, x, y, radius, count FROM mob_spot UNION ALL "
                + "SELECT id, spawn_x, spawn_y, spawn_radius, spawn_count FROM mob m WHERE NOT EXISTS (SELECT 1 FROM mob_spot s WHERE s.mob_id = m.id) "
                + "ORDER BY 1, 3, 2").query(MobSpot.class).list();
    }

    /** Puts gold in a hero's purse and returns what is in it now; null if the hero is gone. */
    CompletableFuture<Long> addGold(long heroId, long amount) {
        return CompletableFuture.supplyAsync(() -> db.sql("UPDATE hero SET gold = least(gold + ?, 4000000000) WHERE id = ? RETURNING gold")
                .params(amount, heroId).query(Long.class).optional().orElse(null), thread);
    }

    CompletableFuture<Progress> progress(long heroId) {
        return CompletableFuture.supplyAsync(() -> readProgress(heroId), thread);
    }

    /** Gives experience, going up as many levels as it pays for. */
    CompletableFuture<Progress> addExp(long heroId, long amount) {
        return CompletableFuture.supplyAsync(() -> {
            Progress now = readProgress(heroId);
            if (now == null) {
                return null;
            }
            int level = now.level();
            long exp = now.exp() + amount;
            while (level < Progress.MAX_LEVEL && exp >= Progress.needed(level)) {
                exp -= Progress.needed(level);
                level++;
            }
            if (level >= Progress.MAX_LEVEL) {
                exp = Math.min(exp, Progress.needed(level));      // the bar stays full at the top
            }
            db.sql("UPDATE hero SET level = ?, exp = ? WHERE id = ?").params(level, exp, heroId).update();
            return new Progress(level, exp, now.strength(), now.agility(), now.energy());
        }, thread);
    }

    /** Spends free points on one attribute; nothing changes when there are not that many. */
    CompletableFuture<Progress> addStat(long heroId, int stat, int count) {
        String column = new String[] {"strength", "agility", "energy"}[stat];
        return CompletableFuture.supplyAsync(() -> {
            db.sql("UPDATE hero SET " + column + " = " + column + " + ? WHERE id = ? AND "
                    + "? * (level - 1) + ? - strength - agility - energy >= ?")
                    .params(count, heroId, Progress.POINTS_PER_LEVEL, Progress.START_SUM, count).update();
            return readProgress(heroId);
        }, thread);
    }

    private Progress readProgress(long heroId) {
        return db.sql("SELECT level, exp, strength, agility, energy FROM hero WHERE id = ?").param(heroId)
                .query(Progress.class).optional().orElse(null);
    }

    void saveHp(long heroId, long hp) {
        thread.execute(() -> {
            try {
                db.sql("UPDATE hero SET hp = least(?, max_hp) WHERE id = ?").params(hp, heroId).update();
            } catch (RuntimeException e) {
                log.error("Could not save the health of hero {}", heroId, e);
            }
        });
    }

    void savePosition(long heroId, int mapId, int x, int y) {
        thread.execute(() -> {
            try {
                db.sql("UPDATE hero SET map_id = ?, tile_x = ?, tile_y = ? WHERE id = ?")
                        .params(mapId, x, y, heroId).update();
            } catch (RuntimeException e) {
                log.error("Could not save the position of hero {}", heroId, e);
            }
        });
    }

    @PreDestroy
    void close() throws InterruptedException {
        thread.shutdown();
        thread.awaitTermination(10, TimeUnit.SECONDS);
    }
}
