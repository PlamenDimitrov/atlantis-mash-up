package com.atlantismashup.server.game;

import jakarta.annotation.PreDestroy;
import java.security.SecureRandom;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * The whole live game, in memory. One thread owns it: everything that reads or changes a session is
 * queued onto that thread, so no locks are needed and two logins can never both win.
 * The database is only touched on enter, on leave and every half minute.
 */
@Component
public class World {

    /** What the admin page may know about a hero that is in the world. */
    public record Live(long heroId, int mapId, int x, int y, String transport) {}

    private static final Logger log = LoggerFactory.getLogger(World.class);
    private static final int TICK_MS = 50;
    private static final double TILES_PER_SECOND = 6; // the client walks 600 Unreal units per second
    private static final double DIAGONAL = Math.sqrt(2);
    private static final int SNAP_TILES = 3;
    private static final long TIMEOUT_MS = 10_000;
    private static final long TICKET_MS = 60_000;
    private static final long SAVE_MS = 30_000;

    private record Ticket(long accountId, long expires) {}

    private static final class Session {
        final long key;
        final long accountId;
        GameConnection connection;
        long heroId;
        int heroClass, mapId, x, y, goalX, goalY, ackSeq;
        boolean seqSeen, dirty, changed;
        double progress;
        double snapBudget = SNAP_TILES; // how far a client may claim to be ahead; refills with walking speed
        long heard = System.currentTimeMillis(), sent, saved = System.currentTimeMillis();

        Session(long key, long accountId) {
            this.key = key;
            this.accountId = accountId;
        }
    }

    private final HeroStore store;
    private final SecureRandom random = new SecureRandom();
    private final Map<Long, Ticket> tickets = new HashMap<>();
    private final Map<Long, Session> sessions = new HashMap<>(); // by session key
    private final Map<Long, Session> byAccount = new HashMap<>();
    private final Map<Long, Live> online = new ConcurrentHashMap<>(); // copy for other threads
    private final ScheduledExecutorService loop =
            Executors.newSingleThreadScheduledExecutor(r -> new Thread(r, "world"));
    private long ticks;

    World(HeroStore store) {
        this.store = store;
        loop.scheduleAtFixedRate(this::safeTick, TICK_MS, TICK_MS, TimeUnit.MILLISECONDS);
    }

    /** A successful password check buys a key that opens one game session. */
    CompletableFuture<Long> issueKey(long accountId) {
        return CompletableFuture.supplyAsync(() -> {
            long key = random.nextLong();
            tickets.put(key, new Ticket(accountId, System.currentTimeMillis() + TICKET_MS));
            return key;
        }, loop);
    }

    void enter(long key, long heroId, int version, GameConnection connection) {
        loop.execute(() -> {
            if (version != Protocol.VERSION) {
                reject(connection, Protocol.WRONG_VERSION);
                return;
            }
            Session session = sessions.get(key);
            if (session != null) { // same session, asked again or switching between UDP and TCP
                session.heard = System.currentTimeMillis();
                if (session.connection != connection) {
                    session.connection.close();
                    session.connection = connection;
                }
                if (session.heroId != 0) {
                    welcome(session);
                }
                return;
            }
            Ticket ticket = tickets.remove(key);
            if (ticket == null || ticket.expires < System.currentTimeMillis()) {
                reject(connection, Protocol.BAD_SESSION);
                return;
            }
            Session old = byAccount.get(ticket.accountId);
            if (old != null) { // one login at a time: the new one wins
                reject(old.connection, Protocol.LOGGED_IN_ELSEWHERE);
                remove(old);
            }
            Session fresh = new Session(key, ticket.accountId);
            fresh.connection = connection;
            sessions.put(key, fresh);
            byAccount.put(ticket.accountId, fresh);
            // Loaded after any save of the old session, because the store has one thread.
            store.load(heroId).whenCompleteAsync((hero, error) -> entered(fresh, hero), loop);
        });
    }

    private void entered(Session session, HeroStore.StoredHero hero) {
        if (sessions.get(session.key) != session) {
            return; // replaced while loading
        }
        if (hero == null || hero.accountId() != session.accountId) {
            reject(session.connection, Protocol.BAD_SESSION);
            remove(session);
            return;
        }
        session.heroId = hero.id();
        session.heroClass = List.of("RIFLE", "MAGE", "WARRIOR", "MEDIC").indexOf(hero.heroClass());
        session.mapId = hero.mapId();
        session.x = session.goalX = hero.x();
        session.y = session.goalY = hero.y();
        publish(session);
        welcome(session);
        log.info("Hero {} is online over {} at {},{}", hero.name(), session.connection.transport(), hero.x(), hero.y());
    }

    /** A UDP packet from a known session: follows the phone to a new address. */
    void follow(long key, GameConnection from) {
        loop.execute(() -> {
            Session session = sessions.get(key);
            if (session != null && "UDP".equals(session.connection.transport())) {
                session.connection = from;
            }
        });
    }

    void receive(long key, Protocol.ClientMessage message) {
        loop.execute(() -> {
            Session session = sessions.get(key);
            if (session == null || session.heroId == 0) {
                return;
            }
            session.heard = System.currentTimeMillis();
            switch (message) {
                case Protocol.Move move -> move(session, move);
                case Protocol.Leave leave -> remove(session);
                case Protocol.Ping ping -> { }
                case Protocol.Enter enter -> { }
            }
        });
    }

    private void move(Session s, Protocol.Move move) {
        // 16-bit sequence numbers wrap around; "newer" means less than half a circle ahead.
        if (s.seqSeen && ((move.seq() - s.ackSeq) & 0xFFFF) > 0x7FFF || s.seqSeen && move.seq() == s.ackSeq) {
            s.changed = true; // answered again, so the client stops resending
            return;
        }
        s.seqSeen = true;
        s.ackSeq = move.seq();
        int ahead = Math.max(Math.abs(move.fromX() - s.x), Math.abs(move.fromY() - s.y));
        if (ahead > 0 && ahead <= s.snapBudget) {
            s.snapBudget -= ahead;
            s.x = move.fromX();
            s.y = move.fromY();
            s.progress = 0;
        }
        // Too far off: the server keeps its own tile and the client is corrected by the next State.
        s.goalX = move.goalX();
        s.goalY = move.goalY();
        s.changed = true;
    }

    private void safeTick() {
        try {
            tick();
        } catch (RuntimeException e) {
            log.error("World tick failed", e); // never let one error stop the loop
        }
    }

    private void tick() {
        long now = System.currentTimeMillis();
        ticks++;
        tickets.values().removeIf(t -> t.expires < now);
        for (Session s : new ArrayList<>(sessions.values())) {
            if (now - s.heard > TIMEOUT_MS) {
                log.info("Session of hero {} timed out", s.heroId);
                remove(s);
                continue;
            }
            if (s.heroId == 0) {
                continue;
            }
            s.snapBudget = Math.min(SNAP_TILES, s.snapBudget + TILES_PER_SECOND * TICK_MS / 1000);
            walk(s);
            if (ticks % 2 == 0 && (s.changed || now - s.sent >= 1000)) { // at most 10 per second
                s.connection.send(Protocol.state(s.ackSeq, s.x, s.y, s.goalX, s.goalY));
                s.changed = false;
                s.sent = now;
            }
            if (s.dirty && now - s.saved >= SAVE_MS) {
                save(s);
            }
        }
    }

    /** Diagonal first, then straight: the same path the client walks. */
    private void walk(Session s) {
        if (s.x == s.goalX && s.y == s.goalY) {
            s.progress = 0;
            return;
        }
        s.progress += TILES_PER_SECOND * TICK_MS / 1000;
        while (s.x != s.goalX || s.y != s.goalY) {
            int dx = Integer.signum(s.goalX - s.x);
            int dy = Integer.signum(s.goalY - s.y);
            double cost = dx != 0 && dy != 0 ? DIAGONAL : 1;
            if (s.progress < cost) {
                return;
            }
            s.progress -= cost;
            s.x += dx;
            s.y += dy;
            s.dirty = s.changed = true;
            publish(s);
        }
    }

    private void welcome(Session s) {
        s.connection.send(Protocol.welcome(s.heroId, s.heroClass, s.mapId, s.x, s.y));
    }

    private void publish(Session s) {
        online.put(s.heroId, new Live(s.heroId, s.mapId, s.x, s.y, s.connection.transport()));
    }

    private void save(Session s) {
        store.savePosition(s.heroId, s.mapId, s.x, s.y);
        s.dirty = false;
        s.saved = System.currentTimeMillis();
    }

    private void remove(Session s) {
        if (s.heroId != 0) {
            save(s);
            online.remove(s.heroId);
        }
        sessions.remove(s.key);
        byAccount.remove(s.accountId, s);
        s.connection.close();
    }

    private void reject(GameConnection connection, int reason) {
        connection.send(Protocol.rejected(reason));
    }

    // ---- for the admin API ----

    public Map<Long, Live> online() {
        return online;
    }

    public void teleport(long heroId, int mapId, int x, int y) {
        loop.execute(() -> sessions.values().stream().filter(s -> s.heroId == heroId).forEach(s -> {
            s.mapId = mapId;
            s.x = s.goalX = x;
            s.y = s.goalY = y;
            s.snapBudget = 0;
            s.changed = true;
            publish(s);
            welcome(s);
        }));
    }

    public void kickHero(long heroId) {
        loop.execute(() -> new ArrayList<>(sessions.values()).stream().filter(s -> s.heroId == heroId)
                .forEach(this::kick));
    }

    public void kickAccount(long accountId) {
        loop.execute(() -> {
            tickets.values().removeIf(t -> t.accountId == accountId);
            Session s = byAccount.get(accountId);
            if (s != null) {
                kick(s);
            }
        });
    }

    private void kick(Session s) {
        reject(s.connection, Protocol.REMOVED_BY_ADMIN);
        remove(s);
    }

    @PreDestroy
    void close() throws InterruptedException {
        loop.execute(() -> new ArrayList<>(sessions.values()).forEach(this::remove));
        loop.shutdown();
        loop.awaitTermination(5, TimeUnit.SECONDS);
    }
}
