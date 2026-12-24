package com.atlantismashup.server.game;

/** The kinds of damage: architecture/game-mechanics/damage-types/README.md. The ordinal is "kind" in the Damage message. */
enum DamageKind {
    /** After armor (physical) or magic armor (magic); works on monsters and heroes. */
    NORMAL(1),
    /** Chances of normal damage only (hero.double_chance and so on), never of pure. */
    DOUBLE(2),
    FATAL(3),
    /** Small ticks over time, from monsters' spells. */
    POISON(1),
    /** Ignores armor and only ever hits heroes. Nothing deals it yet: there is no PvP. */
    PURE(1),
    /** A chance of normal damage like double and fatal. What it does is not decided yet: it only has its own look. */
    TRUE_STRIKE(1);

    final int times;

    DamageKind(int times) {
        this.times = times;
    }

    /** What normal damage is made of. The hero's own attribute raises his: strength or agility physical, energy magic. */
    enum School {
        PHYSICAL, MAGIC;

        /** 0 rifle, 1 mage, 2 warrior, 3 medic. */
        static School of(int heroClass) {
            return heroClass == 1 || heroClass == 3 ? MAGIC : PHYSICAL;
        }
    }
}
