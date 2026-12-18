package com.atlantismashup.server.admin;

import com.atlantismashup.server.admin.AdminModel.HeroClass;
import java.util.List;
import java.util.concurrent.ThreadLocalRandom;

/** Makes up the name, class, level and place of a new bot. */
final class BotFactory {

    record Bot(String name, HeroClass heroClass, int mapId, int tileX, int tileY, int level) {}

    private static final List<String> FIRST = List.of("Ar", "Bel", "Cor", "Dra", "Eli", "Fen", "Gal", "Hal", "Ira",
            "Kor", "Lum", "Mir", "Nor", "Ori", "Pel", "Ran", "Sol", "Tor", "Vel", "Zan");
    private static final List<String> SECOND = List.of("an", "ek", "ia", "on", "ra", "is", "or", "ena", "ik", "us");
    private static final int MIDDLE = 128; // the tile at the centre of every map

    /** A random bot. mapId null picks a map; number keeps the name apart from the others. */
    static Bot random(Integer mapId, long number) {
        var random = ThreadLocalRandom.current();
        int map = mapId != null ? mapId : random.nextInt(1, 4);
        String name = FIRST.get(random.nextInt(FIRST.size())) + SECOND.get(random.nextInt(SECOND.size())) + number;
        int dx, dy;
        if (map == 2) {
            // UnderwaterCity: in the open rings of the bubble, or out in the sea; never among the shops.
            double where = random.nextDouble();
            double radius = where < 0.15 ? random.nextDouble(3, 6)
                    : where < 0.30 ? random.nextDouble(23.5, 26) : random.nextDouble(33, 72);
            double angle = random.nextDouble(Math.PI * 2);
            dx = (int) Math.round(Math.cos(angle) * radius);
            dy = (int) Math.round(Math.sin(angle) * radius);
        } else {
            dx = random.nextInt(-60, 61);
            dy = random.nextInt(-60, 61);
        }
        HeroClass[] classes = HeroClass.values();
        return new Bot(name, classes[random.nextInt(classes.length)], map, MIDDLE + dx, MIDDLE + dy,
                random.nextInt(1, 51));
    }

    private BotFactory() {}
}
