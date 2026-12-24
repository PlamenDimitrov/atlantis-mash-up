package com.atlantismashup.server.game;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Arena EXP, the rules and the numbers: one arena for each 50 levels, 1 to 3 heroes, waves for ten minutes, then a boss for each.
 * Every run has a map id of its own from FIRST_MAP up, so nobody sees another run; they all share the walk map "skyarena".
 * World.java plays the runs. Numbers: game.arena.* (first guesses, to be tuned).
 */
@Component
class Arena {
    static final int FIRST_MAP = 100, RUNS = 50, TIER_LEVELS = 50, LAST_LEVEL = 750, MOST_PLAYERS = 3;
    static final int NONE = 0, LOBBY = 1, FIGHT = 2, BOSS = 3, OVER = 4;      // the phase of ArenaState
    /** Where the heroes start and come back to life, side by side on the first of the two islands (game/unreal_export/build_sky_arena.py). */
    static final int[][] STARTS = {{100, 156}, {98, 158}, {102, 154}};

    final long lobbyMs, waveMs, bossMs, overMs;
    final int waves;
    private final int[] times;

    Arena(@Value("${game.arena.lobby-seconds:90}") int lobby, @Value("${game.arena.wave-seconds:60}") int wave, @Value("${game.arena.waves:10}") int waves,
            @Value("${game.arena.boss-seconds:120}") int boss, @Value("${game.arena.over-seconds:15}") int over,
            @Value("${game.arena.exp-times:15,16,17}") int[] times) {
        this.lobbyMs = lobby * 1000L;
        this.waveMs = wave * 1000L;
        this.bossMs = boss * 1000L;
        this.overMs = over * 1000L;
        this.waves = waves;
        this.times = times;
    }

    static boolean isRun(int mapId) {
        return mapId >= FIRST_MAP;
    }

    /** 0: up to level 49, 1: 50 to 99 ... 14: 700 to 750. */
    static int tier(int level) {
        return Math.clamp(level, 0, LAST_LEVEL - 1) / TIER_LEVELS;
    }

    /** How many times the usual experience a group gets for a kill, all together. */
    int times(int players) {
        return times[Math.clamp(players, 1, times.length) - 1];
    }

    /** Monsters alive around each hero: more with every few tiers and waves, never more than a phone can draw for three heroes. */
    static int crowd(int tier, int wave) {
        return Math.min(12, 6 + tier / 4 + wave / 3);
    }

    /** Later waves are stronger: 6% for each one. */
    static double strength(int wave) {
        return 1 + 0.06 * (wave - 1);
    }

    /** What one hero gets for one kill: the part of a level this kind gives where it lives, times the arena's, shared by the group. */
    long exp(HeroStore.MobType kind, int heroLevel, int players) {
        double part = kind.expReward() / (double) HeroStore.Progress.needed(kind.level());
        return Math.max(1, Math.round(part * HeroStore.Progress.needed(heroLevel) * times(players) / Math.max(1, players)));
    }

    /** The kinds of one tier whose level is nearest to the hero's. */
    static List<HeroStore.MobType> near(Collection<HeroStore.MobType> all, int mobTier, int level, int count) {
        return new ArrayList<>(all.stream().filter(t -> t.tier() == mobTier && t.expReward() > 0)
                .sorted(Comparator.comparingInt((HeroStore.MobType t) -> Math.abs(t.level() - level)).thenComparingInt(HeroStore.MobType::id)).limit(count).toList());
    }

    /** The same monster on a run's map with the numbers of the hero's level. */
    static HeroStore.MobType fit(HeroStore.MobType t, int mapId, int level, double strength) {
        double by = Math.max(1, level) / (double) Math.max(1, t.level());
        return new HeroStore.MobType(t.id(), t.code(), t.name(), level, most(t.maxHp() * by * strength), (int) Math.round(t.armor() * by), (int) Math.round(t.magicArmor() * by),
                most(t.dmgMin() * by * strength), most(t.dmgMax() * by * strength), t.hitChance(), t.attackSpeed(), t.attackRange(), mapId,
                t.spawnX(), t.spawnY(), t.spawnRadius(), t.spawnCount(), t.respawnSeconds(), t.goldMax(), t.expReward(), t.tier());
    }

    private static int most(double number) {
        return (int) Math.clamp(Math.round(number), 1, 10_000_000);
    }
}
