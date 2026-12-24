package com.atlantismashup.server.game;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * The walk map of each map that has one: 256 x 256 bytes (row y * 256 + x, y up) made from the high level idea
 * pictures by game/unreal_export/build_walkmap.py. Bit 1 is a safe zone, bit 4 is not walkable.
 * A map without a file has no rules: every tile is walkable and the player picks running or walking.
 *
 * Underwater maps: in a safe zone a hero only walks; outside it swims (running speed, a swimming animation).
 */
@Component
public class WalkMaps {

    public static final int SAFE = 1, BLOCKED = 4, TUNNEL = 32;   // in a tunnel a hero only walks
    public static final int RUNNING = 0, WALKING = 1, SWIMMING = 2;   // the "gait" of Move, State and Actor

    private record Rules(byte[] tiles, int spawnX, int spawnY, boolean underwater) {}

    private static final Logger log = LoggerFactory.getLogger(WalkMaps.class);
    private final Map<Integer, Rules> byMap = new HashMap<>();

    WalkMaps(@Value("${game.maps-dir:../../game/maps}") String dir) {
        load(1, dir, "landcity", 209, 54, false);   // Land City (south-east corner): next to the welcome fountain
        load(2, dir, "watercity1", 43, 46, true);    // WaterCity1: the fountain square of Poseidonia
        load(3, dir, "dungeon", 233, 225, false);    // The Under-Labyrinth: the Dungeon Camp (build_under_labyrinth.py)
        load(4, dir, "watercity2", 20, 17, true);    // WaterCity2: the warp from Poseidonia
        load(5, dir, "cinderforum", 24, 24, false);  // Cinder Forum: the temple court (plan_cinderforum.py)
        load(6, dir, "ravnsfjord", 220, 31, false);  // Ravnsfjord: the harbour camp (build_ravnsfjord.py)
        load(7, dir, "hinokawa", 32, 26, false);     // Hinokawa: the shrine court (build_hinokawa.py)
        load(8, dir, "meridian", 224, 230, false);   // Meridian: the station (build_meridian.py)
        load(Arena.FIRST_MAP, dir, "skyarena", 128, 176, false);     // the arena in the sky, for every run (build_sky_arena.py)
    }

    private void load(int mapId, String dir, String folder, int spawnX, int spawnY, boolean underwater) {
        Path file = Path.of(dir, folder, "walkmap.bin");
        try {
            byte[] tiles = Files.readAllBytes(file);
            if (tiles.length != 256 * 256) {
                throw new IOException("expected 65536 bytes, got " + tiles.length);
            }
            byMap.put(mapId, new Rules(tiles, spawnX, spawnY, underwater));
            log.info("Walk map of map {} loaded from {}", mapId, file.toAbsolutePath());
        } catch (IOException e) {
            log.warn("No walk map for map {} ({}): every tile is walkable there", mapId, e.getMessage());
        }
    }

    /** All runs of the arena stand on the same ground. */
    private Rules rules(int mapId) {
        return byMap.get(Arena.isRun(mapId) ? Arena.FIRST_MAP : mapId);
    }

    private int at(Rules rules, int x, int y) {
        return x < 0 || y < 0 || x > 255 || y > 255 ? BLOCKED : rules.tiles[y * 256 + x];
    }

    boolean walkable(int mapId, int x, int y) {
        Rules rules = rules(mapId);
        return rules == null || (at(rules, x, y) & BLOCKED) == 0;
    }

    /**
     * Whether one step (to one of the 8 neighbours) is allowed: the tile is walkable and a diagonal step does not squeeze
     * past a blocked corner (both straight neighbours must be walkable too). The client has the same rule (WalkMap.cpp).
     */
    boolean step(int mapId, int x, int y, int toX, int toY) {
        return walkable(mapId, toX, toY) && (x == toX || y == toY || walkable(mapId, toX, y) && walkable(mapId, x, toY));
    }

    /** Whether the walk from one tile to another (diagonal first, then straight) is free all the way. */
    boolean clear(int mapId, int x, int y, int toX, int toY) {
        while (x != toX || y != toY) {
            int nx = x + Integer.signum(toX - x), ny = y + Integer.signum(toY - y);
            if (!step(mapId, x, y, nx, ny)) {
                return false;
            }
            x = nx;
            y = ny;
        }
        return true;
    }

    boolean safe(int mapId, int x, int y) {
        Rules rules = rules(mapId);
        return rules != null && (at(rules, x, y) & SAFE) != 0;
    }

    /** The gait a hero has on this tile. chosen is what the player asked for; it counts only where there are no zone rules. */
    int gait(int mapId, int x, int y, int chosen) {
        Rules rules = rules(mapId);
        if (rules == null || !rules.underwater) {
            return rules != null && (at(rules, x, y) & TUNNEL) != 0 ? WALKING : chosen;
        }
        return safe(mapId, x, y) ? WALKING : SWIMMING;
    }

    /** The raw 256 x 256 tiles of a map, for the admin map page; null when the map has no walk map. */
    public byte[] tiles(int mapId) {
        Rules rules = rules(mapId);
        return rules == null ? null : rules.tiles;
    }

    /** Where a hero stands when its saved tile is not walkable (a hero saved before this map had a walk map). */
    int[] spawn(int mapId) {
        Rules rules = rules(mapId);
        return rules == null ? null : new int[] {rules.spawnX, rules.spawnY};
    }
}
