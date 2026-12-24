package com.atlantismashup.server.game;

/**
 * One number for how strong a hero is: 70 % of his damage per second on one target without armor, and 30 % of his attack.
 * Only normal hits count, no skills yet. architecture/game-mechanics/player-power-rating/README.md
 */
final class Power {
    private static final double DPS_SHARE = 0.7, ATTACK_SHARE = 0.3;

    private Power() {}

    /** Attack: the most a normal hit does, as the player sees it. Chances: of 10,000. */
    static long of(int attack, int hitChance, double attackSpeed, int doubleChance, int trueStrikeChance, int fatalChance) {
        double hit = attack * (1 + World.LOWEST_HIT) / 2;
        double times = 1 + (doubleChance * (DamageKind.DOUBLE.times - 1) + trueStrikeChance * (DamageKind.TRUE_STRIKE.times - 1)
                + fatalChance * (DamageKind.FATAL.times - 1)) / 10_000.0;
        double hitsPerSecond = 1000.0 / World.swing(attackSpeed);
        double dps = hit * times * Math.min(100, hitChance) / 100 * hitsPerSecond;
        return Math.round(DPS_SHARE * dps + ATTACK_SHARE * attack);
    }
}
