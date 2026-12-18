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
 * Every hero stands in the world, played or not, and a player is told about the ones nearby.
 * The database is touched on enter, on leave, every half minute, and to reread the hero list.
 */
@Component
public class World {

    /** What the admin page may know about a hero that is in the world. */
    public record Live(long heroId, int mapId, int x, int y, String transport) {}

    private static final Logger log = LoggerFactory.getLogger(World.class);
    private static final int TICK_MS = 50;
    /** Running: 18% slower than the old 6 tiles per second. The hero Blueprint's RunningSpeed must match (100 Unreal units per tile). */
    private static final double RUNNING_TILES_PER_SECOND = 6 * (1 - 0.18);
    /** Walking: half of running. The Blueprint's walking speed is RunningSpeed / 2. */
    private static final double WALKING_TILES_PER_SECOND = RUNNING_TILES_PER_SECOND / 2;
    private static final double TILES_PER_SECOND = RUNNING_TILES_PER_SECOND;   // bots, and the budget a client may be ahead by
    private static final int RUNNING = WalkMaps.RUNNING, WALKING = WalkMaps.WALKING;   // the "gait" of a Move, State and Actor

    /** Swimming goes at the running speed; only walking is slower. */
    private static double tilesPerSecond(int gait) {
        return gait == WALKING ? WALKING_TILES_PER_SECOND : RUNNING_TILES_PER_SECOND;
    }
    private static final double DIAGONAL = Math.sqrt(2);
    private static final int SNAP_TILES = 3;
    private static final long TIMEOUT_MS = 10_000;
    private static final long TICKET_MS = 60_000;
    private static final long SAVE_MS = 30_000;
    private static final int VIEW_TILES = 32;       // how far a player is told about other heroes
    private static final long REPEAT_MS = 1000;     // a standing hero is mentioned again this often
    private static final int ROSTER_TICKS = 40;     // the hero list is reread this often (admin changes)
    private static final int MOST_SHOWN = 40;       // a player hears of the nearest heroes only: a phone must draw them
    private static final int WANDER_TILES = 4;      // how far a bot strays from where it was made

    private record Ticket(long accountId, long expires) {}

    /** A hero standing in the world while nobody plays it. */
    private record Body(int heroClass, int mapId, int x, int y) {}

    /** Another hero as it is right now. */
    private record Seen(long id, int heroClass, int mapId, int x, int y, int goalX, int goalY, int gait) {
        int distance(Session from) {
            return Math.max(Math.abs(x - from.x), Math.abs(y - from.y));
        }
    }

    /** A bot: a hero without an account, walked around its home tile by the server. Never saved. */
    private static final class Bot {
        int homeX, homeY, mapId, x, y, goalX, goalY, savedX, savedY;   // saved: the tile in the database
        double progress;
        long restUntil;
    }

    /** What a player was last told about another hero. */
    private record Told(int x, int y, int goalX, int goalY, int gait, long at) {}

    private static final class Session {
        final long key;
        final long accountId;
        GameConnection connection;
        long heroId;
        int heroClass, mapId, x, y, goalX, goalY, ackSeq, gait;
        long hp = -1, maxHp, mana, maxMana;     // what the client was last told (hp -1: nothing yet)
        boolean seqSeen, dirty, changed;
        final Map<Long, Told> told = new HashMap<>();
        double progress;
        double snapBudget = SNAP_TILES; // how far a client may claim to be ahead; refills with walking speed
        long heard = System.currentTimeMillis(), sent, saved = System.currentTimeMillis();

        Session(long key, long accountId) {
            this.key = key;
            this.accountId = accountId;
        }
    }

    private final HeroStore store;
    private final WalkMaps maps;
    private final SecureRandom random = new SecureRandom();
    private final Map<Long, Ticket> tickets = new HashMap<>();
    private final Map<Long, Session> sessions = new HashMap<>(); // by session key
    private final Map<Long, Session> byAccount = new HashMap<>();
    private final Map<Long, Live> online = new ConcurrentHashMap<>(); // copy for other threads
    private final ScheduledExecutorService loop =
            Executors.newSingleThreadScheduledExecutor(r -> new Thread(r, "world"));
    private final Map<Long, Body> bodies = new HashMap<>(); // every hero, by id
    private final Map<Long, Bot> bots = new HashMap<>();
    private final Map<Long, Live> botsNow = new ConcurrentHashMap<>(); // copy for other threads
    private long ticks;

    World(HeroStore store, WalkMaps maps) {
        this.store = store;
        this.maps = maps;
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
        session.heroClass = classNumber(hero.heroClass());
        session.mapId = hero.mapId();
        int[] at = placed(hero.mapId(), hero.x(), hero.y());
        session.x = session.goalX = at[0];
        session.y = session.goalY = at[1];
        session.dirty = at[0] != hero.x() || at[1] != hero.y();
        publish(session);
        welcome(session);
        sendVitals(session, hero);
        log.info("Hero {} is online over {} at {},{}", hero.name(), session.connection.transport(), hero.x(), hero.y());
    }

    /** The tile itself, or the map's spawn tile when it is not walkable there. */
    private int[] placed(int mapId, int x, int y) {
        int[] spawn = maps.spawn(mapId);
        return maps.walkable(mapId, x, y) || spawn == null ? new int[] {x, y} : spawn;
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
                case Protocol.Teleport tp -> debugTeleport(session, tp);
                case Protocol.InventoryRequest request -> sendInventory(session);
                case Protocol.Enter enter -> { }
            }
        });
    }

    /** The client's inventory window: one message per item, all numbered, and one empty message when there is nothing. */
    private void sendInventory(Session s) {
        long heroId = s.heroId;
        store.inventory(heroId).whenCompleteAsync((items, error) -> {
            if (error != null || sessions.get(s.key) != s || s.heroId != heroId) {
                return;
            }
            if (items.isEmpty()) {
                s.connection.send(Protocol.inventoryItem(0, 0, 0, 0, 255, 255, 0, 0));
            }
            for (int i = 0; i < items.size(); i++) {
                HeroStore.StoredItem it = items.get(i);
                s.connection.send(Protocol.inventoryItem(i, items.size(), it.id(), it.itemId(), it.x(), it.y(), it.quantity(),
                        it.equipped() ? 1 : 0));
            }
        }, loop);
    }

    /** Tells the client its health and mana when they are new or changed (the admin edits them in the database). */
    private void sendVitals(Session s, HeroStore.StoredHero h) {
        if (s.hp == h.hp() && s.maxHp == h.maxHp() && s.mana == h.mana() && s.maxMana == h.maxMana()) {
            return;
        }
        s.hp = h.hp();
        s.maxHp = h.maxHp();
        s.mana = h.mana();
        s.maxMana = h.maxMana();
        s.connection.send(Protocol.vitals(s.hp, s.maxHp, s.mana, s.maxMana));
    }

    /** Debug menu: the hero asks to be moved to a map and tile. Maps 1 to 4 only; a blocked tile becomes the map's spawn. */
    private void debugTeleport(Session s, Protocol.Teleport tp) {
        if (tp.mapId() < 1 || tp.mapId() > 4) {
            return;
        }
        s.mapId = tp.mapId();
        int[] at = placed(s.mapId, tp.x(), tp.y());
        s.x = s.goalX = at[0];
        s.y = s.goalY = at[1];
        s.snapBudget = 0;
        s.changed = true;
        publish(s);
        welcome(s);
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
        if (ahead > 0 && ahead <= s.snapBudget && maps.walkable(s.mapId, move.fromX(), move.fromY())) {
            s.snapBudget -= ahead;
            s.x = move.fromX();
            s.y = move.fromY();
            s.progress = 0;
        }
        // Too far off: the server keeps its own tile and the client is corrected by the next State.
        s.goalX = move.goalX();
        s.goalY = move.goalY();
        s.gait = move.gait() == WALKING ? WALKING : RUNNING;      // the player's choice; zones may override it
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
        if (ticks % ROSTER_TICKS == 1) {
            store.all().whenCompleteAsync(this::roster, loop);
        }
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
                s.connection.send(Protocol.state(s.ackSeq, s.x, s.y, s.goalX, s.goalY, gaitOf(s)));
                s.changed = false;
                s.sent = now;
            }
            if (s.dirty && now - s.saved >= SAVE_MS) {
                save(s);
            }
        }
        bots.forEach((id, bot) -> wander(id, bot, now));
        if (ticks % 2 == 0) {
            tellAboutOthers(now);
        }
    }

    private void roster(List<HeroStore.StoredHero> heroes, Throwable error) {
        if (error != null) {
            log.error("Could not read the heroes", error);
            return;
        }
        bodies.clear();
        for (HeroStore.StoredHero h : heroes) {
            Session playing = sessions.values().stream().filter(s -> s.heroId == h.id()).findFirst().orElse(null);
            if (playing != null) {
                sendVitals(playing, h);
            }
        }
        heroes.forEach(h -> {
            int[] at = placed(h.mapId(), h.x(), h.y());
            bodies.put(h.id(), new Body(classNumber(h.heroClass()), h.mapId(), at[0], at[1]));
        });
        bots.keySet().retainAll(bodies.keySet());
        botsNow.keySet().retainAll(bodies.keySet());
        sessions.values().forEach(s -> s.told.keySet().retainAll(bodies.keySet()));
        for (HeroStore.StoredHero h : heroes) {
            if (h.accountId() != 0) {
                continue;
            }
            Bot bot = bots.get(h.id());
            if (bot == null || bot.savedX != h.x() || bot.savedY != h.y() || bot.mapId != h.mapId()) {
                bot = new Bot(); // new, or moved by the admin
                int[] at = placed(h.mapId(), h.x(), h.y());
                bot.savedX = h.x();
                bot.savedY = h.y();
                bot.homeX = bot.x = bot.goalX = at[0];
                bot.homeY = bot.y = bot.goalY = at[1];
                bot.mapId = h.mapId();
                bot.restUntil = System.currentTimeMillis() + random.nextInt(5000);
                bots.put(h.id(), bot);
                botsNow.put(h.id(), new Live(h.id(), h.mapId(), at[0], at[1], "BOT"));
            }
        }
    }

    /** Stand a while, walk somewhere close to home, stand again. Same path rule as players. */
    private void wander(long id, Bot bot, long now) {
        if (bot.x == bot.goalX && bot.y == bot.goalY) {
            if (now >= bot.restUntil) {
                bot.goalX = Math.clamp(bot.homeX + random.nextInt(-WANDER_TILES, WANDER_TILES + 1), 0, 255);
                bot.goalY = Math.clamp(bot.homeY + random.nextInt(-WANDER_TILES, WANDER_TILES + 1), 0, 255);
                bot.progress = 0;
            }
            return;
        }
        bot.progress += tilesPerSecond(maps.gait(bot.mapId, bot.x, bot.y, RUNNING)) * TICK_MS / 1000;
        int dx = Integer.signum(bot.goalX - bot.x);
        int dy = Integer.signum(bot.goalY - bot.y);
        double cost = dx != 0 && dy != 0 ? DIAGONAL : 1;
        if (bot.progress < cost) {
            return;
        }
        if (!maps.walkable(bot.mapId, bot.x + dx, bot.y + dy)) {
            bot.goalX = bot.x;
            bot.goalY = bot.y;
            bot.progress = 0;
            bot.restUntil = now + 1000 + random.nextInt(3000);
            return;
        }
        bot.progress -= cost;
        bot.x += dx;
        bot.y += dy;
        botsNow.put(id, new Live(id, bot.mapId, bot.x, bot.y, "BOT"));
        if (bot.x == bot.goalX && bot.y == bot.goalY) {
            bot.restUntil = now + 2000 + random.nextInt(6000);
        }
    }

    private static int classNumber(String heroClass) {
        return List.of("RIFLE", "MAGE", "WARRIOR", "MEDIC").indexOf(heroClass);
    }

    /** Sent when it changes, and once a second otherwise, so a lost packet or a newcomer is covered. */
    private void tellAboutOthers(long now) {
        Map<Long, Session> played = new HashMap<>();
        sessions.values().stream().filter(s -> s.heroId != 0).forEach(s -> played.put(s.heroId, s));
        for (Session viewer : played.values()) {
            List<Seen> near = new ArrayList<>();
            bodies.forEach((id, body) -> {
                if (id == viewer.heroId) {
                    return;
                }
                Session other = played.get(id);
                Bot bot = bots.get(id);
                Seen seen = other != null
                        ? new Seen(id, body.heroClass, other.mapId, other.x, other.y, other.goalX, other.goalY, gaitOf(other))
                        : bot != null ? new Seen(id, body.heroClass, bot.mapId, bot.x, bot.y, bot.goalX, bot.goalY, maps.gait(bot.mapId, bot.x, bot.y, RUNNING))
                        : new Seen(id, body.heroClass, body.mapId, body.x, body.y, body.x, body.y, RUNNING);
                if (seen.mapId == viewer.mapId && seen.distance(viewer) <= VIEW_TILES) {
                    near.add(seen);
                } else {
                    viewer.told.remove(id); // the client forgets it after a few seconds of silence
                }
            });
            near.sort(java.util.Comparator.comparingInt((Seen s) -> s.distance(viewer)).thenComparingLong(Seen::id));
            for (Seen seen : near.subList(0, Math.min(MOST_SHOWN, near.size()))) {
                long id = seen.id;
                int x = seen.x, y = seen.y, goalX = seen.goalX, goalY = seen.goalY, gait = seen.gait;
                Told last = viewer.told.get(id);
                if (last != null && last.x == x && last.y == y && last.goalX == goalX && last.goalY == goalY && last.gait == gait
                        && now - last.at < REPEAT_MS) {
                    continue;
                }
                viewer.told.put(id, new Told(x, y, goalX, goalY, gait, now));
                viewer.connection.send(Protocol.actor((int) (ticks & 0xFFFF), id, seen.heroClass, x, y, goalX, goalY, gait));
            }
        }
    }

    /** Diagonal first, then straight: the same path the client walks. */
    private void walk(Session s) {
        if (s.x == s.goalX && s.y == s.goalY) {
            s.progress = 0;
            return;
        }
        s.progress += tilesPerSecond(gaitOf(s)) * TICK_MS / 1000;
        while (s.x != s.goalX || s.y != s.goalY) {
            int dx = Integer.signum(s.goalX - s.x);
            int dy = Integer.signum(s.goalY - s.y);
            double cost = dx != 0 && dy != 0 ? DIAGONAL : 1;
            if (s.progress < cost) {
                return;
            }
            if (!maps.walkable(s.mapId, s.x + dx, s.y + dy)) {   // a wall, or deep water: stop here
                s.goalX = s.x;
                s.goalY = s.y;
                s.progress = 0;
                s.changed = true;
                return;
            }
            s.progress -= cost;
            s.x += dx;
            s.y += dy;
            s.dirty = s.changed = true;
            publish(s);
        }
    }

    /** What this hero walks at on its tile: zones decide on a map that has them, the player's choice elsewhere. */
    private int gaitOf(Session s) {
        return maps.gait(s.mapId, s.x, s.y, s.gait);
    }

    private void welcome(Session s) {
        s.hp = -1; // the vitals follow again, after a new welcome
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
            Body body = bodies.get(s.heroId);
            if (body != null) { // it stays where the player left it
                bodies.put(s.heroId, new Body(body.heroClass, s.mapId, s.x, s.y));
            }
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

    /** Where the wandering bots are right now. */
    public Map<Long, Live> bots() {
        return botsNow;
    }

    public void teleport(long heroId, int mapId, int x, int y) {
        loop.execute(() -> sessions.values().stream().filter(s -> s.heroId == heroId).forEach(s -> {
            s.mapId = mapId;
            int[] at = placed(mapId, x, y);
            s.x = s.goalX = at[0];
            s.y = s.goalY = at[1];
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
