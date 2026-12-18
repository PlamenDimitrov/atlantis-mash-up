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
        int map = mapId != null ? mapId : random.nextInt(1, 4);   // the random pick keeps to the first three maps
        String name = FIRST.get(random.nextInt(FIRST.size())) + SECOND.get(random.nextInt(SECOND.size())) + number;
        int dx, dy;
        int x, y;
        if (map == 2 || map == 4) {
            // WaterCity1 starts at the fountain square of Poseidonia, WaterCity2 at the warp. The server moves a bot
            // that lands on a blocked tile to the map's spawn tile.
            x = (map == 2 ? 43 : 20) + random.nextInt(-5, 6);
            y = (map == 2 ? 46 : 17) + random.nextInt(-5, 6);
        } else {
            x = MIDDLE + random.nextInt(-60, 61);
            y = MIDDLE + random.nextInt(-60, 61);
        }
        HeroClass[] classes = HeroClass.values();
        return new Bot(name, classes[random.nextInt(classes.length)], map, x, y,
                random.nextInt(1, 51));
    }

    private BotFactory() {}
}
