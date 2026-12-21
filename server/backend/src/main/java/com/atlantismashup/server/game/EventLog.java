package com.atlantismashup.server.game;

import jakarta.annotation.PreDestroy;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

/**
 * What heroes do, one row each (table game_event), for balancing and for spotting cheats. The world loop only puts a
 * row in a queue; a separate thread writes the queue in batches every two seconds, so logging never slows the game.
 * Nothing is read back by the game. The columns a, b, c mean something different for each kind (see architecture/events-log).
 */
@Component
public class EventLog {

    private static final Logger log = LoggerFactory.getLogger(EventLog.class);
    private static final int MOST_QUEUED = 50_000; // a database outage must not fill the memory

    record Row(long at, long heroId, String kind, boolean auto, int mapId, int level, int a, int b, int c) {}

    private final JdbcClient db;
    private final ConcurrentLinkedQueue<Row> queue = new ConcurrentLinkedQueue<>();
    private final ScheduledExecutorService writer = Executors.newSingleThreadScheduledExecutor(r -> new Thread(r, "event-log"));

    EventLog(JdbcClient db) {
        this.db = db;
        writer.scheduleWithFixedDelay(this::flush, 2, 2, TimeUnit.SECONDS);
    }

    void add(long heroId, String kind, boolean auto, int mapId, int level, int a, int b, int c) {
        if (queue.size() < MOST_QUEUED) {
            queue.add(new Row(System.currentTimeMillis(), heroId, kind, auto, mapId, level, a, b, c));
        }
    }

    private void flush() {
        List<Row> rows = new ArrayList<>();
        for (Row row; rows.size() < 2000 && (row = queue.poll()) != null; ) {
            rows.add(row);
        }
        if (rows.isEmpty()) {
            return;
        }
        try {
            for (Row r : rows) {
                db.sql("INSERT INTO game_event (at, hero_id, kind, auto, map_id, hero_level, a, b, c) "
                        + "VALUES (to_timestamp(? / 1000.0), ?, ?, ?, ?, ?, ?, ?, ?)")
                        .params(r.at(), r.heroId(), r.kind(), r.auto(), r.mapId(), r.level(), r.a(), r.b(), r.c()).update();
            }
        } catch (RuntimeException e) {
            log.error("Could not write {} events", rows.size(), e); // lost: the log is not worth stopping the game for
        }
    }

    @PreDestroy
    void close() {
        writer.shutdown();
        try {
            writer.awaitTermination(3, TimeUnit.SECONDS);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        flush();
    }
}
