package com.atlantismashup.server.game;

import com.atlantismashup.server.admin.ItemService;
import jakarta.annotation.PreDestroy;
import java.security.SecureRandom;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Collection;
import java.util.List;
import java.util.PriorityQueue;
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

    /** What the admin page may know about a monster. */
    public record MobLive(long id, int typeId, int mapId, int x, int y, int hp, int maxHp, boolean alive) {}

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
    private static final long MOB_ID_BASE = 0x80000000L;   // monster ids never meet hero ids
    private static final double MOB_TILES_PER_SECOND = 3.5;
    private static final int BOSS_SPLASH_TILES = 2;
    private static final int MOB_WANDER_TILES = 2;  // camps stay tight: one place reaches the whole camp
    private static final int MOST_ATTACKERS = 3;    // normal monsters that go for one hero at the same time
    private static final int BOSS_RARE_PERCENT = 50, ELITE_RARE_PERCENT = 20;   // first numbers, tuned later
    private static final int WHITE_DROP_PERCENT = 3; // a normal monster drops a plain grade 1 piece of its killer's class
    private static final int QUEST_KEEPER = 1;      // the Land City keeper takes and gives quests
    private static final int KILL_HEAL_PERCENT = 8; // a kill gives back this much health, so a camp can be farmed for long
    private static final int AGGRO_TILES = 8;       // a monster notices a hero this close
    private static final int LEASH_TILES = 20;      // and gives up when it is this far from where it spawned
    private static final long CORPSE_MS = 3000;     // a dead monster is still told about for this long (death animation)
    private static final long REGEN_QUIET_MS = 5000; // a hero heals when nothing hit it or was hit by it for this long
    private static final int GRENADE = 0, NOVA = 1, RIPPLE = 2, SPLASH = 3;     // skill_definition ids
    private static final int GRENADE_DAMAGE = 5000, GRENADE_FLIGHT_MS = 600, CAST_MS = 300, SPLASH_MS = 250;
    private static final int REVOLVER_TIMES = 2;
    // the Medic's Attack Drone (her second hand): it shoots by itself, for half her damage, with its own reach
    private static final int DRONE_EVERY_MS = 2200, DRONE_RANGE = 7;
    private static final int GOLD_PICK_MS = 1500, GOLD_FLY_MS = 400;     // the client flies the coins for 0.4 s
    private static final int SWING_MS = 1600;       // time between two hits at attack speed 100; 200 is twice as fast

    /** Stepping on (x, y) of a map puts a hero at (toX, toY), beside the portal at the other end. The level draws them. */
    private record Portal(int mapId, int x, int y, int toMap, int toX, int toY) {
        /** To that map's spawn tile. */
        static final int SPAWN = -1;
    }

    private static final List<Portal> PORTALS = List.of(
            new Portal(1, 199, 47, 1, 76, 170),     // the city -> the Cyclopean plateau
            new Portal(1, 78, 170, 1, 201, 47),     // and back
            new Portal(1, 108, 116, 2, Portal.SPAWN, Portal.SPAWN),     // the lake -> Water City
            new Portal(2, 43, 40, 1, 111, 116));                        // Water City's safe zone -> back to the lake

    // Same keeper IDs and server tiles as CityNpc.cpp.
    private record Keeper(int map, int x, int y) {}
    private static final Map<Integer, Keeper> KEEPERS = Map.of(1, new Keeper(1, 210, 48), 2, new Keeper(2, 46, 47));
    private record VaultReply(int result, List<ItemService.VaultItem> items) {}

    /** One monster standing in the world. */
    private static final class MobInst {
        final long id;
        final HeroStore.MobType type;
        int x, y, goalX, goalY, hp, homeX, homeY;
        boolean alive = true;
        double progress;
        long restUntil, nextAttack, diedAt, respawnAt, targetHero;

        MobInst(long id, HeroStore.MobType type) {
            this.id = id;
            this.type = type;
        }

        int percent() {
            return alive ? Math.max(1, (int) Math.ceil(hp * 100.0 / type.maxHp())) : 0;
        }
    }

    /** What a player was last told about a monster. */
    private record ToldMob(int x, int y, int goalX, int goalY, int percent, int state, long at) {}

    private record Ticket(long accountId, long expires) {}

    /** A hero standing in the world while nobody plays it. */
    private record Body(int heroClass, long gear, int rare, int mapId, int x, int y) {}

    /** Another hero as it is right now. */
    private record Seen(long id, int heroClass, long gear, int rare, int mapId, int x, int y, int goalX, int goalY, int gait) {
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
        long sentMaxHp, sentMana, sentMaxMana;
        long curHp;                             // the real health: combat changes it, the database follows
        int dmgMin = 30, dmgMax = 40, hitChance = 85, armor = 20, attackRange = 1;
        double attackSpeed = 100;              // 100 is the base; agility adds halves
        int sentRange, sentSpeed, sentDmg, sentArmor;
        long gear, sentGear;
        int rare, sentRare;                     // one bit a worn place: the piece there is a rare one
        HeroStore.QuestState quest;             // null until read
        boolean auto;                           // the client says it is in auto mode (for the event log only)
        int level;
        long gold, sentGold;
        boolean changingItems;                  // one move or equip at a time
        long vaultRequest;
        VaultReply vaultReply;
        Map<Integer, HeroStore.LearnedSkill> skills = Map.of();    // by skill id, read on entering
        long nextRevolver;                      // the rifle hero's second weapon has its own, slower cadence
        long nextDrone;                         // the Medic's drone shoots on its own clock
        final Map<Integer, Long> skillReady = new HashMap<>();   // by skill id: when it may be used again
        long targetMob, nextAttack, lastCombat, regenAt;
        boolean hpDirty;
        final Map<Long, ToldMob> toldMobs = new HashMap<>();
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
    private final EventLog events;
    private final List<HeroStore.Quest> quests;
    private final WalkMaps maps;
    private final ItemService items;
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
    private final Map<Long, MobInst> mobs = new HashMap<>();
    private final PriorityQueue<MobInst> respawns = new PriorityQueue<>(java.util.Comparator.comparingLong((MobInst m) -> m.respawnAt));
    private final Map<Long, MobLive> mobsNow = new ConcurrentHashMap<>(); // copy for other threads
    private long ticks;

    World(HeroStore store, WalkMaps maps, ItemService items, EventLog events) {
        this.items = items;
        this.events = events;
        this.store = store;
        this.maps = maps;
        this.quests = store.quests();
        long next = MOB_ID_BASE;
        for (HeroStore.MobType type : store.mobTypes()) {
            for (int i = 0; i < type.spawnCount(); i++) {
                MobInst mob = new MobInst(next++, type);
                place(mob);
                mobs.put(mob.id, mob);
                publish(mob);
            }
        }
        log.info("{} monsters spawned", mobs.size());
        loop.scheduleAtFixedRate(this::safeTick, TICK_MS, TICK_MS, TimeUnit.MILLISECONDS);
    }

    // ---- who may share a tile: a hero and a monster may, two monsters never, two heroes only in a safe zone ----

    /** Whether another hero (played, a bot, or standing offline) is on the tile. */
    private boolean heroOn(long self, int mapId, int x, int y) {
        if (maps.safe(mapId, x, y)) {
            return false;       // in town heroes stand together
        }
        for (Session s : sessions.values()) {
            if (s.heroId != 0 && s.heroId != self && s.mapId == mapId && s.x == x && s.y == y) {
                return true;
            }
        }
        for (Map.Entry<Long, Body> e : bodies.entrySet()) {
            long id = e.getKey();
            if (id == self || heroById(id) != null) {
                continue;   // a played hero was looked at above, where it really is
            }
            Bot bot = bots.get(id);
            Body body = e.getValue();
            if (bot != null ? bot.mapId == mapId && bot.x == x && bot.y == y : body.mapId == mapId && body.x == x && body.y == y) {
                return true;
            }
        }
        return false;
    }

    private boolean mobOn(MobInst self, int mapId, int x, int y) {
        for (MobInst m : mobs.values()) {
            if (m != self && m.alive && m.type.mapId() == mapId && m.x == x && m.y == y) {
                return true;
            }
        }
        return false;
    }

    /** The tile, or the nearest walkable one no other hero stands on: for logging in, coming back and teleports. */
    private int[] freeForHero(long self, int mapId, int x, int y) {
        for (int ring = 0; ring <= 6; ring++) {
            for (int dy = -ring; dy <= ring; dy++) {
                for (int dx = -ring; dx <= ring; dx++) {
                    if (Math.max(Math.abs(dx), Math.abs(dy)) == ring && maps.walkable(mapId, x + dx, y + dy)
                            && !heroOn(self, mapId, x + dx, y + dy)) {
                        return new int[] {x + dx, y + dy};
                    }
                }
            }
        }
        return new int[] {x, y};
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
        at = freeForHero(hero.id(), hero.mapId(), at[0], at[1]);
        session.x = session.goalX = at[0];
        session.y = session.goalY = at[1];
        session.dirty = at[0] != hero.x() || at[1] != hero.y();
        publish(session);
        welcome(session);
        applyStored(session, hero);
        ev(session, "LOGIN", 0, 0, 0);
        session.curHp = hero.hp();
        sendVitals(session);
        store.quest(session.heroId).whenCompleteAsync((quest, error) -> {
            if (error != null) {
                log.error("Could not read the quest of hero {}", hero.id(), error);
            } else if (sessions.get(session.key) == session && session.heroId == hero.id()) {
                session.quest = quest;
                sendQuest(session);
            }
        }, loop);
        store.skills(session.heroId).whenCompleteAsync((skills, error) -> {
            if (error != null) {
                log.error("Could not read the skills of hero {}", hero.id(), error);
            } else if (sessions.get(session.key) == session && session.heroId == hero.id()) {
                session.skills = skills.stream()
                        .collect(java.util.stream.Collectors.toUnmodifiableMap(HeroStore.LearnedSkill::skillId, k -> k));
                log.info("Hero {} knows {}", hero.name(), skills.stream().map(k -> k.code() + " " + k.rank()).toList());
            }
        }, loop);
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
                case Protocol.MapTravel travel -> mapTravel(session, travel.mapId());
                case Protocol.VaultRequest request -> vault(session, request);
                case Protocol.InventoryRequest request -> sendInventory(session);
                case Protocol.MoveItem move -> changeItems(session,
                        heroId -> items.move(heroId, move.instanceId(), move.x(), move.y()));
                case Protocol.EquipItem equip -> changeItems(session,
                        heroId -> items.equip(heroId, equip.instanceId(), equip.on() != 0));
                case Protocol.EquipAll all -> changeItems(session,
                        heroId -> { if (all.action() == 0) { items.unequipAll(heroId); } else { items.equipBest(heroId); } });
                case Protocol.UseSkill use -> useSkill(session, use);
                case Protocol.SellItem sell -> sell(session, sell.instanceId());
                case Protocol.QuestRequest quest -> questRequest(session, quest.action());
                case Protocol.StatsRequest request -> store.progress(session.heroId)
                        .whenCompleteAsync((progress, error) -> sendProgress(session.heroId, progress, error, 0), loop);
                case Protocol.AddStat add -> {
                    if (add.stat() <= 2 && add.count() > 0) {
                        long heroId = session.heroId;
                        store.addStat(heroId, add.stat(), add.count())
                                .whenCompleteAsync((progress, error) -> sendProgress(heroId, progress, error, 0), loop);
                        // queued behind the change on the database thread, so it reads the new numbers
                        store.load(heroId).whenCompleteAsync((hero, error) -> {
                            if (hero != null && sessions.get(session.key) == session && session.heroId == heroId) {
                                applyStored(session, hero);
                                sendVitals(session);
                            }
                        }, loop);
                    }
                }
                case Protocol.Attack attack -> {
                    session.targetMob = mobs.containsKey(attack.targetId()) ? attack.targetId() : 0;
                    log.info("Hero {} attacks monster {}", session.heroId, session.targetMob);   // 0: stopped
                }
                case Protocol.Enter enter -> { }
            }
        });
    }

    private boolean atKeeper(Session s, int keeperId) {
        Keeper keeper = KEEPERS.get(keeperId);
        return keeper != null && s.curHp > 0 && s.mapId == keeper.map()
                && maps.safe(s.mapId, s.x, s.y) && reaches(4, s.x, s.y, keeper.x(), keeper.y());
    }

    private void vault(Session s, Protocol.VaultRequest request) {
        if (request.requestId() == 0 || request.requestId() < s.vaultRequest) {
            return;
        }
        if (!atKeeper(s, request.keeperId())) {
            sendVault(s, request.requestId(), new VaultReply(1, List.of()));
            return;
        }
        if (request.requestId() == s.vaultRequest) {
            if (s.vaultReply != null) {
                sendVault(s, request.requestId(), s.vaultReply);
            }
            return;
        }
        if (s.changingItems) {
            return; // the client retries this request
        }
        s.vaultRequest = request.requestId();
        s.vaultReply = null;
        s.changingItems = true;
        long heroId = s.heroId;
        store.itemQuery(() -> {
            int result = request.instanceId() == 0 ? 0
                    : items.vaultTransfer(heroId, request.instanceId(), request.deposit() != 0);
            return new VaultReply(result, items.vault(heroId));
        }).whenCompleteAsync((reply, error) -> {
            s.changingItems = false;
            if (sessions.get(s.key) != s || s.heroId != heroId) {
                return;
            }
            s.vaultReply = error == null ? reply : new VaultReply(4, List.of());
            if (atKeeper(s, request.keeperId())) {
                sendVault(s, request.requestId(), s.vaultReply);
            }
            if (error == null && request.instanceId() != 0 && reply.result() == 0) {
                sendInventory(s);
            }
        }, loop);
    }

    private void sendVault(Session s, long request, VaultReply reply) {
        if (reply.items().isEmpty()) {
            s.connection.send(Protocol.vaultItem(request, 0, 0, reply.result(), 0, 0, 0, 0, 0));
        }
        for (int i = 0; i < reply.items().size(); i++) {
            ItemService.VaultItem item = reply.items().get(i);
            s.connection.send(Protocol.vaultItem(request, i, reply.items().size(), reply.result(),
                    item.id(), item.itemId(), item.quantity(), item.stored() ? 1 : 0,
                    item.rare() ? 1 : 0));
        }
    }

    /**
     * A move or equip the client asked for. The item rules decide; the answer is the inventory as it is afterwards
     * (unchanged when refused), and new numbers and gear when something was worn or taken off.
     */
    private void changeItems(Session s, java.util.function.LongConsumer change) {
        if (s.changingItems) {
            return;
        }
        s.changingItems = true;
        long heroId = s.heroId;
        store.change(heroId, () -> change.accept(heroId)).whenCompleteAsync((hero, error) -> {
            s.changingItems = false;
            if (sessions.get(s.key) != s || s.heroId != heroId) {
                return;
            }
            if (error != null) {
                log.info("Item change of hero {} refused: {}", heroId, error.getCause().getMessage());
            } else if (hero != null) {
                applyStored(s, hero);
                sendVitals(s);
                Body body = bodies.get(heroId);
                if (body != null) {
                    bodies.put(heroId, new Body(body.heroClass, hero.gear(), hero.rare(), body.mapId, body.x, body.y));
                }
            }
            sendInventory(s);
        }, loop);
    }

    /** The client's inventory window: one message per item, all numbered, and one empty message when there is nothing. */
    private void sendInventory(Session s) {
        long heroId = s.heroId;
        store.inventory(heroId).whenCompleteAsync((items, error) -> {
            if (error != null || sessions.get(s.key) != s || s.heroId != heroId) {
                return;
            }
            if (items.isEmpty()) {
                s.connection.send(Protocol.inventoryItem(0, 0, 0, 0, 255, 255, 0, 0, 0));
            }
            for (int i = 0; i < items.size(); i++) {
                HeroStore.StoredItem it = items.get(i);
                s.connection.send(Protocol.inventoryItem(i, items.size(), it.id(), it.itemId(), it.x(), it.y(), it.quantity(),
                        it.equipped() ? 1 : 0, it.rare() ? 1 : 0));
            }
        }, loop);
    }

    /** The numbers the admin keeps in the database. Health comes from there too, unless a fight changed it a moment ago. */
    private void applyStored(Session s, HeroStore.StoredHero h) {
        s.maxHp = h.maxHp();
        s.level = h.level();
        s.mana = h.mana();
        s.maxMana = h.maxMana();
        s.dmgMin = h.dmgMin();
        s.dmgMax = h.dmgMax();
        s.hitChance = h.hitChance();
        s.armor = h.armor();
        s.attackSpeed = h.attackSpeed();
        s.attackRange = h.attackRange();
        s.gear = h.gear();
        s.rare = h.rare();
        s.gold = h.gold();
        if (System.currentTimeMillis() - s.lastCombat > 2 * REGEN_QUIET_MS && !s.hpDirty) {
            s.curHp = h.hp();
        }
        s.curHp = Math.min(s.curHp, h.maxHp());
    }

    /** Tells the client its health and mana when they are new or changed. */
    private void sendVitals(Session s) {
        if (s.hp == s.curHp && s.sentMaxHp == s.maxHp && s.sentMana == s.mana && s.sentMaxMana == s.maxMana
                && s.sentRange == s.attackRange && s.sentSpeed == (int) s.attackSpeed && s.sentDmg == (s.dmgMin + s.dmgMax) / 2
                && s.sentArmor == s.armor && s.sentGear == s.gear && s.sentGold == s.gold && s.sentRare == s.rare) {
            return;
        }
        s.hp = s.curHp;
        s.connection.send(Protocol.vitals(s.hp, s.maxHp, s.mana, s.maxMana, s.attackRange, (int) s.attackSpeed,
                (s.dmgMin + s.dmgMax) / 2, s.armor, s.gear, s.gold, s.rare));
        s.sentRare = s.rare;
        s.sentDmg = (s.dmgMin + s.dmgMax) / 2;
        s.sentArmor = s.armor;
        s.sentGear = s.gear;
        s.sentGold = s.gold;
        s.sentRange = s.attackRange;
        s.sentSpeed = (int) s.attackSpeed;
        s.sentMaxHp = s.maxHp;
        s.sentMana = s.mana;
        s.sentMaxMana = s.maxMana;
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

    private void mapTravel(Session s, int mapId) {
        if (mapId < 1 || mapId > 4 || s.curHp <= 0) {
            return;
        }
        int[] spawn = mapId == 3 ? new int[] {128, 128} : maps.spawn(mapId);
        if (spawn != null) {
            arrive(s, mapId, spawn);
        }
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
        if (ahead > 0 && ahead <= s.snapBudget && maps.clear(s.mapId, s.x, s.y, move.fromX(), move.fromY())
                && !heroOn(s.heroId, s.mapId, move.fromX(), move.fromY())) {   // never across a river or wall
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
            if ((s.dirty || s.hpDirty) && now - s.saved >= SAVE_MS) {
                save(s);
            }
        }
        bots.forEach((id, bot) -> wander(id, bot, now));
        fight(now);
        if (ticks % 2 == 0) {
            tellAboutOthers(now);
            tellAboutMobs(now);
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
                applyStored(playing, h);
                sendVitals(playing);
            }
        }
        heroes.forEach(h -> {
            int[] at = placed(h.mapId(), h.x(), h.y());
            bodies.put(h.id(), new Body(classNumber(h.heroClass()), h.gear(), h.rare(), h.mapId(), at[0], at[1]));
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
        if (!maps.step(bot.mapId, bot.x, bot.y, bot.x + dx, bot.y + dy) || heroOn(id, bot.mapId, bot.x + dx, bot.y + dy)) {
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

    // ---- monsters and fights ----

    /** Open ground: every tile within two steps is walkable, so no monster stands against the lava, the river or a rock. */
    private boolean open(int mapId, int x, int y) {
        for (int dx = -2; dx <= 2; dx++) {
            for (int dy = -2; dy <= 2; dy++) {
                if (!maps.walkable(mapId, x + dx, y + dy)) {
                    return false;
                }
            }
        }
        return true;
    }

    /** Whether no other monster was made within three tiles of this one. */
    private boolean roomy(MobInst m, int x, int y) {
        return mobs.values().stream().allMatch(o -> o == m || o.type.mapId() != m.type.mapId() || distance(o.homeX, o.homeY, x, y) > 1);
    }

    /** A random tile in the spawn area: open ground away from the others, or failing that any free walkable one. */
    private void place(MobInst m) {
        HeroStore.MobType t = m.type;
        int x = t.spawnX(), y = t.spawnY();
        for (int tries = 0; tries < 120; tries++) {
            int tx = Math.clamp(t.spawnX() + random.nextInt(-t.spawnRadius(), t.spawnRadius() + 1), 0, 255);
            int ty = Math.clamp(t.spawnY() + random.nextInt(-t.spawnRadius(), t.spawnRadius() + 1), 0, 255);
            if (maps.walkable(t.mapId(), tx, ty) && !maps.safe(t.mapId(), tx, ty) && !mobOn(m, t.mapId(), tx, ty)
                    && (tries >= 80 || open(t.mapId(), tx, ty) && roomy(m, tx, ty))) {
                x = tx;
                y = ty;
                break;
            }
        }
        m.x = m.goalX = m.homeX = x;
        m.y = m.goalY = m.homeY = y;
        m.hp = t.maxHp();
        m.alive = true;
        m.targetHero = 0;
        m.progress = 0;
        m.restUntil = System.currentTimeMillis() + random.nextInt(4000);
    }

    private void publish(MobInst m) {
        mobsNow.put(m.id, new MobLive(m.id, m.type.id(), m.type.mapId(), m.x, m.y, m.hp, m.type.maxHp(), m.alive));
    }

    private static int distance(int ax, int ay, int bx, int by) {
        return Math.max(Math.abs(ax - bx), Math.abs(ay - by));
    }

    /**
     * Whether the target is within reach: a round area of tiles (the client has the same rule). Range 1 is the eight tiles
     * around, so a melee fighter hits what stands next to it.
     */
    private static boolean reaches(int range, int ax, int ay, int bx, int by) {
        int dx = ax - bx, dy = ay - by;
        return dx * dx + dy * dy <= range * (range + 1);
    }

    private static long swing(double attackSpeed) {
        return Math.round(SWING_MS * 100 / Math.max(10, attackSpeed));
    }

    /** One tick of everything that fights: respawns, the monsters' minds (5 times a second each) and walking, the heroes' swings. */
    private void fight(long now) {
        while (!respawns.isEmpty() && respawns.peek().respawnAt <= now) {
            MobInst m = respawns.poll();
            place(m);
            publish(m);
        }
        java.util.Set<Integer> hot = new java.util.HashSet<>(); // a map nobody is on stands still: no one would see
        sessions.values().stream().filter(s -> s.heroId != 0).forEach(s -> hot.add(s.mapId));
        for (MobInst m : mobs.values()) {
            if (!m.alive || !hot.contains(m.type.mapId())) {
                continue;
            }
            if ((ticks + m.id) % 4 == 0) {
                think(m, now);
            }
            walkMob(m);
        }
        for (Session s : new ArrayList<>(sessions.values())) {
            if (s.heroId == 0) {
                continue;
            }
            if (s.targetMob != 0) {
                heroAttack(s, now);
            }
            droneAttack(s, now);
            if (s.curHp < s.maxHp && s.curHp > 0 && now - s.lastCombat > REGEN_QUIET_MS && now >= s.regenAt) {
                s.regenAt = now + 1000;
                s.curHp = Math.min(s.maxHp, s.curHp + Math.max(1, s.maxHp / 50));
                s.hpDirty = true;
                sendVitals(s);
            }
        }
    }

    private Session nearestHero(MobInst m, int within) {
        Session best = null;
        int bestDistance = within + 1;
        for (Session s : sessions.values()) {
            if (s.heroId == 0 || s.mapId != m.type.mapId() || s.curHp <= 0 || maps.safe(s.mapId, s.x, s.y)) {
                continue;
            }
            int d = distance(m.x, m.y, s.x, s.y);
            if (d < bestDistance) {
                best = s;
                bestDistance = d;
            }
        }
        return best;
    }

    private Session heroById(long heroId) {
        for (Session s : sessions.values()) {
            if (s.heroId == heroId) {
                return s;
            }
        }
        return null;
    }

    private long attackers(long heroId) {
        return mobs.values().stream().filter(m -> m.alive && m.targetHero == heroId).count();
    }

    /** The monster's decision: chase and strike a hero it sees, otherwise stand and wander near home. */
    private void think(MobInst m, long now) {
        Session target = m.targetHero == 0 ? null : heroById(m.targetHero);
        if (target != null && (target.mapId != m.type.mapId() || target.curHp <= 0 || maps.safe(target.mapId, target.x, target.y)
                || distance(m.x, m.y, target.x, target.y) > AGGRO_TILES + 4
                || distance(m.homeX, m.homeY, target.x, target.y) > LEASH_TILES)) {
            target = null;
        }
        if (target == null) {
            m.targetHero = 0;
            target = nearestHero(m, AGGRO_TILES);
            // a camp is many monsters: only a few of them go for a hero (one it hits fights back anyway)
            if (target != null && m.type.tier() == 0 && attackers(target.heroId) >= MOST_ATTACKERS) {
                target = null;
            }
            if (target != null && distance(m.homeX, m.homeY, target.x, target.y) <= LEASH_TILES) {
                m.targetHero = target.heroId;
            } else {
                target = null;
            }
        }
        if (target != null) {
            if (reaches(m.type.attackRange(), m.x, m.y, target.x, target.y)) {
                m.goalX = m.x;
                m.goalY = m.y;
                if (now >= m.nextAttack) {
                    m.nextAttack = now + swing(m.type.attackSpeed());
                    mobStrikes(m, target, now);
                }
            } else {
                m.goalX = target.x;
                m.goalY = target.y;
            }
            return;
        }
        if (m.x == m.goalX && m.y == m.goalY) {
            if (distance(m.x, m.y, m.homeX, m.homeY) > MOB_WANDER_TILES + 2) {
                m.goalX = m.homeX;   // pulled away by a chase: go home
                m.goalY = m.homeY;
            } else if (now >= m.restUntil) {
                int gx = Math.clamp(m.homeX + random.nextInt(-MOB_WANDER_TILES, MOB_WANDER_TILES + 1), 0, 255);
                int gy = Math.clamp(m.homeY + random.nextInt(-MOB_WANDER_TILES, MOB_WANDER_TILES + 1), 0, 255);
                if (open(m.type.mapId(), gx, gy)) {
                    m.goalX = gx;
                    m.goalY = gy;
                }
                m.restUntil = now + 2000 + random.nextInt(5000);
            }
        }
    }

    private void walkMob(MobInst m) {
        if (m.x == m.goalX && m.y == m.goalY) {
            m.progress = 0;
            return;
        }
        Session target = m.targetHero == 0 ? null : heroById(m.targetHero);
        if (target != null && reaches(m.type.attackRange(), m.x, m.y, target.x, target.y)) {
            return;
        }
        m.progress += MOB_TILES_PER_SECOND * TICK_MS / 1000;
        int dx = Integer.signum(m.goalX - m.x);
        int dy = Integer.signum(m.goalY - m.y);
        double cost = dx != 0 && dy != 0 ? DIAGONAL : 1;
        if (m.progress < cost) {
            return;
        }
        // straight at the goal; else round a wall or another monster by a neighbouring direction
        int[][] tries = dx != 0 && dy != 0 ? new int[][] {{dx, dy}, {dx, 0}, {0, dy}}
                : dx != 0 ? new int[][] {{dx, 0}, {dx, 1}, {dx, -1}} : new int[][] {{0, dy}, {1, dy}, {-1, dy}};
        int[] way = null;
        for (int[] t : tries) {
            if (maps.step(m.type.mapId(), m.x, m.y, m.x + t[0], m.y + t[1]) && !mobOn(m, m.type.mapId(), m.x + t[0], m.y + t[1])) {
                way = t;
                break;
            }
        }
        if (way == null) {   // shut in: wait
            m.goalX = m.x;
            m.goalY = m.y;
            m.progress = 0;
            return;
        }
        dx = way[0];
        dy = way[1];
        m.progress -= dx != 0 && dy != 0 ? DIAGONAL : 1;
        m.x += dx;
        m.y += dy;
        publish(m);
    }

    /** Hit chance, then damage: a roll in the range, less by armor. */
    private static int damageRoll(java.util.Random random, int min, int max, int armor) {
        int roll = min >= max ? min : random.nextInt(min, max + 1);
        return Math.max(1, (int) Math.round(roll * 100.0 / (100 + armor)));
    }

    /** One attack. A ranged boss throws water: it hits every hero within two tiles of the one it aims at. */
    private void mobStrikes(MobInst m, Session target, long now) {
        if (m.type.tier() < 2 || m.type.attackRange() <= 1) {
            strike(m, target, m.type.attackRange() > 1 ? 32 : 0, now);
            return;
        }
        int x = target.x, y = target.y;     // a killed hero is moved away, the splash stays where it aimed
        var caught = sessions.values().stream().filter(s -> s != target && s.heroId != 0 && s.mapId == m.type.mapId()
                && s.curHp > 0 && !maps.safe(s.mapId, s.x, s.y) && reaches(BOSS_SPLASH_TILES, x, y, s.x, s.y)).toList();
        strike(m, target, 32 | 64, now);
        caught.forEach(s -> strike(m, s, 4, now));
    }

    private void strike(MobInst m, Session hero, int look, long now) {
        boolean hit = random.nextInt(100) < m.type.hitChance();
        int amount = hit ? damageRoll(random, m.type.dmgMin(), m.type.dmgMax(), hero.armor) : 0;
        hero.curHp = Math.max(0, hero.curHp - amount);
        hero.lastCombat = now;
        hero.hpDirty = true;
        int percent = hero.maxHp <= 0 ? 0 : (int) (hero.curHp * 100 / hero.maxHp);
        tellDamage(m.type.mapId(), m.x, m.y, Protocol.damage(m.id, hero.heroId, amount, 2 | (hit ? 0 : 1) | look, percent));
        store.saveHp(hero.heroId, hero.curHp);
        hero.hpDirty = false;
        if (hero.curHp <= 0) {
            heroDied(hero, m.type.id());
        } else {
            sendVitals(hero);
        }
    }

    /** Back to the map's spawn point with full health; every monster forgets it. */
    private void heroDied(Session s, int mobType) {
        ev(s, "DEATH", mobType, 0, 0);
        log.info("Hero {} was killed", s.heroId);
        s.targetMob = 0;
        s.curHp = s.maxHp;
        s.hpDirty = true;
        for (MobInst m : mobs.values()) {
            if (m.targetHero == s.heroId) {
                m.targetHero = 0;
            }
        }
        int[] spawn = maps.spawn(s.mapId);
        if (spawn != null) {
            spawn = freeForHero(s.heroId, s.mapId, spawn[0], spawn[1]);
            s.x = s.goalX = spawn[0];
            s.y = s.goalY = spawn[1];
        }
        s.snapBudget = 0;
        s.changed = s.dirty = true;
        publish(s);
        welcome(s);
        sendVitals(s);
        save(s);
    }

    private void heroAttack(Session s, long now) {
        MobInst m = mobs.get(s.targetMob);
        if (m == null || !m.alive || m.type.mapId() != s.mapId || s.curHp <= 0) {
            s.targetMob = 0;
            return;
        }
        if (maps.safe(s.mapId, s.x, s.y)) {
            return;
        }
        if (!reaches(s.attackRange, s.x, s.y, m.x, m.y)) {
            return;     // the client walks closer
        }
        // the rifle hero's revolver (worn as second hand, 4 bits from bit 24 of the gear): a heavy extra shot
        if (s.heroClass == 0 && ((s.gear >> 24) & 15) != 0 && now >= s.nextRevolver) {
            s.nextRevolver = now + swing(s.attackSpeed) * 5 / 2;     // 2.5 times slower than the rifle
            strike(s, m, now, REVOLVER_TIMES, 8);
            if (!m.alive) {
                return;
            }
        }
        if (now >= s.nextAttack) {
            s.nextAttack = now + swing(s.attackSpeed);
            strike(s, m, now, 1, 0);
        }
        // the warrior's splash goes with the attack whenever it is ready: it lands one tile ahead, towards the target
        HeroStore.LearnedSkill splash = s.skills.get(SPLASH);
        if (splash != null && now >= s.skillReady.getOrDefault(SPLASH, 0L)) {
            cast(s, splash, s.x + Integer.signum(m.x - s.x), s.y + Integer.signum(m.y - s.y), SPLASH_MS, now);
        }
    }

    /**
     * The Attack Drone: with it in the second hand, a shot now and then at the hero's target, or else at a monster that
     * is after the hero. It never starts a fight of its own, so it cannot pull a camp by itself.
     */
    private void droneAttack(Session s, long now) {
        if (s.heroClass != 3 || ((s.gear >> 24) & 15) == 0 || now < s.nextDrone || s.curHp <= 0
                || maps.safe(s.mapId, s.x, s.y)) {
            return;
        }
        MobInst target = mobs.get(s.targetMob);
        if (target == null || !droneReaches(s, target)) {
            target = null;
            for (MobInst m : mobs.values()) {
                if (m.targetHero == s.heroId && droneReaches(s, m)) {
                    target = m;
                    break;
                }
            }
        }
        if (target == null) {
            return;
        }
        s.nextDrone = now + DRONE_EVERY_MS;
        s.lastCombat = now;
        boolean hit = random.nextInt(100) < s.hitChance;
        int amount = hit ? Math.max(1, damageRoll(random, s.dmgMin, s.dmgMax, target.type.armor()) / 2) : 0;
        target.hp = Math.max(0, target.hp - amount);
        if (target.targetHero == 0) {
            target.targetHero = s.heroId;
        }
        if (target.hp <= 0) {
            die(target, s.heroId, now);
        }
        tellDamage(target.type.mapId(), target.x, target.y,
                Protocol.damage(s.heroId, target.id, amount, 128 | (hit ? 0 : 1), target.percent()));
        publish(target);
    }

    private boolean droneReaches(Session s, MobInst m) {
        return m.alive && m.type.mapId() == s.mapId && reaches(DRONE_RANGE, s.x, s.y, m.x, m.y);
    }

    /** One shot or swing at a monster: may miss; damage is the hero's roll, times the weapon's factor. */
    private void strike(Session s, MobInst m, long now, int times, int flags) {
        s.lastCombat = now;
        boolean hit = random.nextInt(100) < s.hitChance;
        int amount = hit ? times * damageRoll(random, s.dmgMin, s.dmgMax, m.type.armor()) : 0;
        m.hp = Math.max(0, m.hp - amount);
        if (m.targetHero == 0) {
            m.targetHero = s.heroId;
        }
        if (m.hp <= 0) {
            die(m, s.heroId, now);
        }
        tellDamage(m.type.mapId(), m.x, m.y, Protocol.damage(s.heroId, m.id, amount, flags | (hit ? 0 : 1), m.percent()));
        publish(m);
    }

    private void ev(Session s, String kind, int a, int b, int c) {
        events.add(s.heroId, kind, s.auto, s.mapId, s.level, a, b, c);
    }

    private void die(MobInst m, long killer, long now) {
        m.alive = false;
        m.diedAt = now;
        m.respawnAt = now + m.type.respawnSeconds() * 1000L + random.nextInt(m.type.respawnSeconds() * 100 + 1);
        log.info("Hero {} killed monster {} (type {})", killer, m.id, m.type.id());
        respawns.add(m);
        dropGold(m, killer);
        dropRare(m, killer);
        Session slayer = heroById(killer);
        if (slayer != null) {
            questEvent(slayer, "KILL", m.type.id());
            ev(slayer, "KILL", m.type.id(), m.type.expReward(), slayer.maxHp <= 0 ? 0 : (int) (slayer.curHp * 100 / slayer.maxHp));
        }
        if (slayer != null && slayer.curHp > 0 && slayer.curHp < slayer.maxHp) {
            slayer.curHp = Math.min(slayer.maxHp, slayer.curHp + Math.max(1, slayer.maxHp * KILL_HEAL_PERCENT / 100));
            slayer.hpDirty = true;
            sendVitals(slayer);
        }
        int exp = m.type.expReward();
        if (exp > 0) {
            store.addExp(killer, exp).whenCompleteAsync((progress, error) -> sendProgress(killer, progress, error, exp), loop);
        }
    }

    // ---- rare items and quests ----

    /** An elite or a boss may drop a rare piece of its killer's class, straight into the inventory. */
    private void dropRare(MobInst m, long killer) {
        boolean rare = m.type.tier() > 0;
        int chance = m.type.tier() == 2 ? BOSS_RARE_PERCENT : m.type.tier() == 1 ? ELITE_RARE_PERCENT : WHITE_DROP_PERCENT;
        if (random.nextInt(100) >= chance) {
            return;
        }
        giveRare(killer, false, rare, m.x, m.y);
    }

    private void giveRare(long heroId, boolean weaponOnly, boolean rare, int x, int y) {
        store.itemQuery(() -> items.giveGear(heroId, weaponOnly, rare)).whenCompleteAsync((itemId, error) -> {
            if (error != null || itemId == 0) {
                log.warn("Gear drop for hero {} was lost: {}", heroId, error != null ? error.toString() : "no such item");
                return;
            }
            if (itemId < 0) { // no room: it is recycled on the spot, so an hour of farming never fills the bag
                store.addGold(heroId, rare ? ItemService.RECYCLE_RARE : ItemService.RECYCLE_WHITE).whenCompleteAsync((gold, e) -> {
                    Session owner = heroById(heroId);
                    if (e == null && gold != null && owner != null) {
                        owner.gold = gold;
                        sendVitals(owner);
                    }
                }, loop);
                return;
            }
            Session s = heroById(heroId);
            if (s != null) {
                if (rare) {
                    ev(s, "RARE", itemId, 0, 0);
                }
                s.connection.send(Protocol.itemDrop(x, y, itemId, rare ? 1 : 0));
                sendInventory(s);
            }
        }, loop);
    }

    private void sell(Session s, long instanceId) {
        if (!maps.safe(s.mapId, s.x, s.y)) {
            sendInventory(s);
            return;
        }
        ev(s, "RECYCLE", 0, 0, 0);
        changeItems(s, heroId -> items.recycle(heroId, instanceId));
    }

    List<HeroStore.Quest> quests() {
        return quests;
    }

    private static String className(int heroClass) {
        return new String[] {"RIFLE", "MAGE", "WARRIOR", "MEDIC"}[heroClass];
    }

    private List<HeroStore.Quest> line(Session s) {
        String cls = className(s.heroClass);
        return quests.stream().filter(q -> q.heroClass().equals(cls)).toList();
    }

    private void sendQuest(Session s) {
        if (s.quest == null) {
            return;
        }
        List<HeroStore.Quest> line = line(s);
        HeroStore.QuestState state = s.quest;
        if (line.isEmpty() || state.step() > line.size()) {
            s.connection.send(Protocol.quest(state.step(), line.size(), 3, 0, 0));
            return;
        }
        HeroStore.Quest q = line.get(state.step() - 1);
        int status = !state.accepted() ? 0 : state.progress() >= q.need() ? 2 : 1;
        s.connection.send(Protocol.quest(state.step(), line.size(), status, state.progress(), q.need()));
    }

    private void setQuest(Session s, HeroStore.QuestState state) {
        s.quest = state;
        store.saveQuest(s.heroId, state);
        sendQuest(s);
    }

    /** Something happened that the taken quest may count: a kill of a monster type, a skill used, a step taken. */
    private void questEvent(Session s, String kind, int mobId) {
        HeroStore.QuestState state = s.quest;
        List<HeroStore.Quest> line = line(s);
        if (state == null || !state.accepted() || state.step() > line.size()) {
            return;
        }
        HeroStore.Quest q = line.get(state.step() - 1);
        if (!q.kind().equals(kind) || state.progress() >= q.need()
                || kind.equals("KILL") && q.mobId() != mobId
                || kind.equals("VISIT") && (s.mapId != q.mapId() || distance(s.x, s.y, q.visitX(), q.visitY()) > 4)) {
            return;
        }
        setQuest(s, new HeroStore.QuestState(state.step(), true, state.progress() + 1));
    }

    private void questRequest(Session s, int action) {
        HeroStore.QuestState state = s.quest;
        List<HeroStore.Quest> line = line(s);
        if (action == 2 || action == 3) { // the client switched auto mode on or off: only noted
            if (s.auto != (action == 2)) {
                s.auto = action == 2;
                ev(s, s.auto ? "AUTO_ON" : "AUTO_OFF", state == null ? 0 : state.step(), 0, 0);
            }
            return;
        }
        if (action != 1 || state == null || state.step() > line.size() || !atKeeper(s, QUEST_KEEPER)) {
            sendQuest(s);
            return;
        }
        HeroStore.Quest q = line.get(state.step() - 1);
        if (!state.accepted()) {
            ev(s, "QUEST_TAKE", state.step(), 0, 0);
            setQuest(s, new HeroStore.QuestState(state.step(), true, 0));
        } else if (state.progress() >= q.need()) {
            long heroId = s.heroId;
            ev(s, "QUEST_DONE", state.step(), 0, 0);
            setQuest(s, new HeroStore.QuestState(state.step() + 1, false, 0));
            store.addGold(heroId, q.rewardGold()).whenCompleteAsync((gold, error) -> {
                if (error == null && gold != null && sessions.get(s.key) == s && s.heroId == heroId) {
                    s.gold = gold;
                    sendVitals(s);
                }
            }, loop);
            store.addExp(heroId, q.rewardExp())
                    .whenCompleteAsync((progress, error) -> sendProgress(heroId, progress, error, q.rewardExp()), loop);
            if (q.rewardRareWeapon()) {
                giveRare(heroId, true, true, s.x, s.y);
            }
        } else {
            sendQuest(s);
        }
    }

    /** Tells the player of this hero where it stands; gained is the experience it has just got. */
    private void sendProgress(long heroId, HeroStore.Progress p, Throwable error, int gained) {
        if (error != null) {
            log.error("Could not change or read the progress of hero {}", heroId, error);
            return;
        }
        for (Session s : sessions.values()) {
            if (s.heroId == heroId && p != null) {
                if (s.level != 0 && p.level() > s.level) {
                    ev(s, "LEVEL", p.level(), 0, 0);
                }
                s.level = p.level();
                long next = p.level() >= HeroStore.Progress.MAX_LEVEL ? 0 : HeroStore.Progress.needed(p.level());
                s.connection.send(Protocol.progress(p.level(), p.exp(), next, p.strength(),
                        p.agility(), p.energy(), p.points(), gained));
            }
        }
    }

    /**
     * A killed monster drops 0 to its cap in gold for its killer, who picks it up by itself: the client is told where it
     * fell, and the gold is added once it has been picked up and has flown to the hero.
     */
    private void dropGold(MobInst m, long killer) {
        int amount = m.type.goldMax() > 0 ? random.nextInt(m.type.goldMax() + 1) : 0;
        if (amount == 0) {
            return;
        }
        for (Session s : sessions.values()) {
            if (s.heroId == killer) {
                s.connection.send(Protocol.goldDrop(m.x, m.y, amount, GOLD_PICK_MS));
            }
        }
        loop.schedule(() -> store.addGold(killer, amount).whenCompleteAsync((gold, error) -> {
            if (error != null) {
                log.error("Could not give {} gold to hero {}", amount, killer, error);
                return;
            }
            for (Session s : sessions.values()) {
                if (s.heroId == killer && gold != null) {
                    s.gold = gold;
                    sendVitals(s);
                }
            }
        }, loop), GOLD_PICK_MS + GOLD_FLY_MS, TimeUnit.MILLISECONDS);
    }

    /**
     * A pressed skill (grenade, riptide nova, drone ripple): aimed at the chosen monster, or the nearest one, within the
     * hero's range; it lands after its flight over the tiles around that place. The ripple also heals, so with no monster
     * in reach it goes off around the medic. Nothing ticks for the cooldown: the time it ends is kept and looked at here.
     */
    private void useSkill(Session s, Protocol.UseSkill use) {
        long now = System.currentTimeMillis();
        HeroStore.LearnedSkill skill = s.skills.get(use.skill());
        if (skill == null || use.skill() == SPLASH || s.curHp <= 0 || maps.safe(s.mapId, s.x, s.y)
                || now < s.skillReady.getOrDefault(use.skill(), 0L)) {
            return;
        }
        MobInst target = use.targetId() != 0 ? mobs.get(use.targetId())
                : mobs.values().stream().filter(m -> m.alive && m.type.mapId() == s.mapId)
                        .min(java.util.Comparator.comparingInt((MobInst m) -> distance(s.x, s.y, m.x, m.y))).orElse(null);
        if (target != null && (!target.alive || target.type.mapId() != s.mapId
                || !reaches(s.attackRange, s.x, s.y, target.x, target.y))) {
            target = null;
        }
        if (target == null && use.skill() != RIPPLE) {
            return;
        }
        s.lastCombat = now;
        questEvent(s, "SKILL", 0);
        cast(s, skill, target != null ? target.x : s.x, target != null ? target.y : s.y,
                use.skill() == GRENADE ? GRENADE_FLIGHT_MS : CAST_MS, now);
    }

    /** Starts the cooldown, shows the skill to everyone near, and lets it land after flightMs. */
    private void cast(Session s, HeroStore.LearnedSkill skill, int x, int y, int flightMs, long now) {
        s.skillReady.put(skill.skillId(), now + skill.cooldownMs());
        s.connection.send(Protocol.skillCooldown(skill.skillId(), skill.cooldownMs()));
        long heroId = s.heroId;
        int mapId = s.mapId, dmgMin = s.dmgMin, dmgMax = s.dmgMax;
        tellDamage(mapId, x, y, Protocol.skillCast(heroId, skill.skillId(), x, y, skill.effectRadiusCentitiles(), flightMs));
        loop.schedule(() -> land(heroId, skill, mapId, x, y, dmgMin, dmgMax), flightMs, TimeUnit.MILLISECONDS);
    }

    private void land(long heroId, HeroStore.LearnedSkill skill, int mapId, int x, int y, int dmgMin, int dmgMax) {
        try {
            long now = System.currentTimeMillis();
            double times = skill.damageMultiplier().doubleValue();
            int radius = skill.effectRadiusCentitiles();
            for (MobInst m : mobs.values()) {
                if (!m.alive || m.type.mapId() != mapId || !inside(radius, x, y, m.x, m.y)) {
                    continue;
                }
                int amount = skill.skillId() == GRENADE ? GRENADE_DAMAGE
                        : (int) Math.min(65535, Math.round(times * damageRoll(random, dmgMin, dmgMax, m.type.armor())));
                m.hp = Math.max(0, m.hp - amount);
                if (m.targetHero == 0) {
                    m.targetHero = heroId;
                }
                if (m.hp <= 0) {
                    die(m, heroId, now);
                }
                tellDamage(mapId, m.x, m.y, Protocol.damage(heroId, m.id, amount, 4, m.percent()));
                publish(m);
            }
            if (skill.skillId() == RIPPLE) {
                heal(heroId, mapId, x, y, radius, (int) Math.min(65535, Math.round(times * damageRoll(random, dmgMin, dmgMax, 0))));
            }
        } catch (RuntimeException e) {
            log.error("A skill of hero {} failed", heroId, e);
        }
    }

    /** Gives health to the players' heroes standing in the area, and always to the one who cast it. */
    private void heal(long casterId, int mapId, int x, int y, int radius, int amount) {
        for (Session v : sessions.values()) {
            if (v.heroId == 0 || v.mapId != mapId || v.curHp <= 0 || (v.heroId != casterId && !inside(radius, x, y, v.x, v.y))) {
                continue;
            }
            int given = (int) Math.min(amount, v.maxHp - v.curHp);
            if (given <= 0) {
                continue;
            }
            v.curHp += given;
            v.hpDirty = true;
            sendVitals(v);
            int percent = (int) Math.max(1, v.curHp * 100 / Math.max(1, v.maxHp));
            tellDamage(mapId, v.x, v.y, Protocol.damage(casterId, v.heroId, given, 2 | 16, percent));
        }
    }

    /** Whether a tile lies within a radius given in hundredths of a tile. */
    private static boolean inside(int radius, int ax, int ay, int bx, int by) {
        long dx = ax - bx, dy = ay - by;
        return 10000 * (dx * dx + dy * dy) <= (long) radius * radius;
    }

    /** One datagram to every player near the place. */
    private void tellDamage(int mapId, int x, int y, byte[] message) {
        for (Session v : sessions.values()) {
            if (v.heroId != 0 && v.mapId == mapId && distance(v.x, v.y, x, y) <= VIEW_TILES) {
                v.connection.send(message);
            }
        }
    }

    /** Monsters near each player: sent when they change and once a second otherwise, like the other heroes. */
    private void tellAboutMobs(long now) {
        for (Session viewer : sessions.values()) {
            if (viewer.heroId == 0) {
                continue;
            }
            List<MobInst> near = new ArrayList<>();
            for (MobInst m : mobs.values()) {
                boolean visible = m.alive || now - m.diedAt <= CORPSE_MS;
                if (visible && m.type.mapId() == viewer.mapId && distance(m.x, m.y, viewer.x, viewer.y) <= VIEW_TILES) {
                    near.add(m);
                }
            }
            viewer.toldMobs.keySet().retainAll(near.stream().map(m -> m.id).toList());
            near.sort(java.util.Comparator.comparingInt((MobInst m) -> distance(m.x, m.y, viewer.x, viewer.y)).thenComparingLong(m -> m.id));
            for (MobInst m : near.subList(0, Math.min(MOST_SHOWN, near.size()))) {
                int state = m.alive ? 0 : 2;
                ToldMob last = viewer.toldMobs.get(m.id);
                if (last != null && last.x == m.x && last.y == m.y && last.goalX == m.goalX && last.goalY == m.goalY
                        && last.percent == m.percent() && last.state == state && now - last.at < REPEAT_MS) {
                    continue;
                }
                viewer.toldMobs.put(m.id, new ToldMob(m.x, m.y, m.goalX, m.goalY, m.percent(), state, now));
                viewer.connection.send(Protocol.mobActor(m.id, m.type.id(), m.x, m.y, m.goalX, m.goalY, m.percent(), state));
            }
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
                        ? new Seen(id, body.heroClass, body.gear, body.rare, other.mapId, other.x, other.y, other.goalX, other.goalY, gaitOf(other))
                        : bot != null ? new Seen(id, body.heroClass, body.gear, body.rare, bot.mapId, bot.x, bot.y, bot.goalX, bot.goalY, maps.gait(bot.mapId, bot.x, bot.y, RUNNING))
                        : new Seen(id, body.heroClass, body.gear, body.rare, body.mapId, body.x, body.y, body.x, body.y, RUNNING);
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
                viewer.connection.send(Protocol.actor((int) (ticks & 0xFFFF), id, seen.heroClass, x, y, goalX, goalY, gait, seen.gear, seen.rare));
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
            // a wall, deep water or another hero: stop here
            if (!maps.step(s.mapId, s.x, s.y, s.x + dx, s.y + dy) || heroOn(s.heroId, s.mapId, s.x + dx, s.y + dy)) {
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
            questEvent(s, "VISIT", 0);
            for (Portal p : PORTALS) {
                if (p.mapId == s.mapId && p.x == s.x && p.y == s.y) {
                    through(s, p);
                    return;
                }
            }
        }
    }

    /** Through a portal: the hero stops at the other end and the monsters it was fighting are left behind. */
    private void through(Session s, Portal p) {
        int[] to = p.toX == Portal.SPAWN ? maps.spawn(p.toMap) : new int[] {p.toX, p.toY};
        if (to == null) {
            return;   // that map is not there
        }
        arrive(s, p.toMap, to);
    }

    private void arrive(Session s, int mapId, int[] to) {
        s.mapId = mapId;
        int[] at = freeForHero(s.heroId, s.mapId, to[0], to[1]);
        s.x = s.goalX = at[0];
        s.y = s.goalY = at[1];
        s.targetMob = 0;
        s.progress = 0;
        s.snapBudget = 0;
        s.told.clear();
        s.toldMobs.clear();
        s.changed = s.dirty = true;
        publish(s);
        welcome(s);
    }

    /** What this hero walks at on its tile: zones decide on a map that has them, the player's choice elsewhere. */
    private int gaitOf(Session s) {
        return maps.gait(s.mapId, s.x, s.y, s.gait);
    }

    private void welcome(Session s) {
        s.hp = -1; // the vitals follow again, after a new welcome
        s.connection.send(Protocol.welcome(s.heroId, s.heroClass, s.mapId, s.x, s.y));
        mobSpots(s.mapId).forEach(s.connection::send);
    }

    /** One message for each place where monsters were made on this map: the level range and the highest tier there. */
    private java.util.List<byte[]> mobSpots(int mapId) {
        return mobs.values().stream().map(m -> m.type).distinct().filter(t -> t.mapId() == mapId)
                .collect(java.util.stream.Collectors.groupingBy(t -> t.spawnY() * 256 + t.spawnX()))
                .values().stream().map(here -> Protocol.mobSpot(mapId, here.get(0).spawnX(), here.get(0).spawnY(),
                        here.stream().mapToInt(HeroStore.MobType::tier).max().orElse(0),
                        here.stream().mapToInt(HeroStore.MobType::level).min().orElse(1),
                        here.stream().mapToInt(HeroStore.MobType::level).max().orElse(1)))
                .toList();
    }

    private void publish(Session s) {
        online.put(s.heroId, new Live(s.heroId, s.mapId, s.x, s.y, s.connection.transport()));
    }

    private void save(Session s) {
        store.savePosition(s.heroId, s.mapId, s.x, s.y);
        if (s.hpDirty) {
            store.saveHp(s.heroId, s.curHp);
            s.hpDirty = false;
        }
        s.dirty = false;
        s.saved = System.currentTimeMillis();
    }

    private void remove(Session s) {
        if (s.heroId != 0) {
            ev(s, "LOGOUT", 0, 0, 0);
            save(s);
            online.remove(s.heroId);
            Body body = bodies.get(s.heroId);
            if (body != null) { // it stays where the player left it
                bodies.put(s.heroId, new Body(body.heroClass, body.gear, body.rare, s.mapId, s.x, s.y));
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

    /** Every monster, alive or waiting to come back. */
    public Collection<MobLive> mobs() {
        return mobsNow.values();
    }

    /** Where heroes appear on a map (server tile), or null. */
    public int[] spawnOf(int mapId) {
        return maps.spawn(mapId);
    }

    public void teleport(long heroId, int mapId, int x, int y) {
        loop.execute(() -> sessions.values().stream().filter(s -> s.heroId == heroId).forEach(s -> {
            s.mapId = mapId;
            int[] at = placed(mapId, x, y);
            at = freeForHero(heroId, mapId, at[0], at[1]);
            s.x = s.goalX = at[0];
            s.y = s.goalY = at[1];
            s.snapBudget = 0;
            s.changed = true;
            publish(s);
            welcome(s);
        }));
    }

    /** The admin page changed this hero's numbers: a hero in the world takes them over at once. */
    public void reloadHero(long heroId) {
        loop.execute(() -> sessions.values().stream().filter(s -> s.heroId == heroId).forEach(session -> {
            store.progress(heroId).whenCompleteAsync((progress, error) -> sendProgress(heroId, progress, error, 0), loop);
            store.load(heroId).whenCompleteAsync((hero, error) -> {
                if (hero != null && sessions.get(session.key) == session && session.heroId == heroId) {
                    applyStored(session, hero);
                    sendVitals(session);
                }
            }, loop);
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
