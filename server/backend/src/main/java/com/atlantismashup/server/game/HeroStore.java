package com.atlantismashup.server.game;

import jakarta.annotation.PreDestroy;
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
            int level) {}

    record Account(long id, String passwordHash) {}

    private static final Logger log = LoggerFactory.getLogger(HeroStore.class);
    private static final String SELECT =
            "SELECT id, coalesce(account_id, 0) AS account_id, coalesce(slot, 0) AS slot, name, hero_class, map_id, tile_x AS x, tile_y AS y, level FROM hero ";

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

    /** Every hero there is: they all stand in the world, whether someone is playing them or not. */
    CompletableFuture<List<StoredHero>> all() {
        return CompletableFuture.supplyAsync(() -> db.sql(SELECT).query(StoredHero.class).list(), thread);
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
