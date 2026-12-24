package com.atlantismashup.server.game;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/** The strongest heroes by Power, for the leaderboard of the game. Holds only what every player may know about another. */
@RestController
class LeaderboardController {
    /** heroClass: 0 rifle, 1 mage, 2 warrior, 3 medic. classPlace: the place among heroes of that class. */
    record Row(int place, int classPlace, long id, String name, int heroClass, int level, long power) {}

    /** you: the asked hero wherever he stands, or null. */
    record Board(List<Row> heroes, Row you) {}

    private static final int SHOWN = 50;
    private static final long KEPT_MS = 10_000;      // read at most this often, however many ask
    private static final List<String> CLASSES = List.of("RIFLE", "MAGE", "WARRIOR", "MEDIC");

    private final HeroStore store;
    private List<Row> rows = List.of();
    private long readAt;

    LeaderboardController(HeroStore store) {
        this.store = store;
    }

    @GetMapping("/game/api/leaderboard")
    Board leaderboard(@RequestParam(defaultValue = "0") long hero) {
        List<Row> all = rows();
        return new Board(all.stream().filter(r -> r.place() <= SHOWN || r.classPlace() <= SHOWN).toList(),
                all.stream().filter(r -> r.id() == hero).findFirst().orElse(null));
    }

    private synchronized List<Row> rows() {
        long now = System.currentTimeMillis();
        if (now - readAt < KEPT_MS) {
            return rows;
        }
        Map<Long, Map<String, Double>> bonus = store.passives();
        List<Row> found = new ArrayList<>();
        for (HeroStore.StoredHero h : store.all().join()) {
            if (h.accountId() == 0) {
                continue;       // a bot
            }
            Map<String, Double> b = bonus.getOrDefault(h.id(), Map.of());
            int attack = (int) Math.round(h.dmgMax() * (1 + b.getOrDefault("DAMAGE", 0.0) / 100));
            long power = Power.of(attack, (int) Math.round(h.hitChance() + b.getOrDefault("HIT", 0.0)),
                    h.attackSpeed() + b.getOrDefault("SPEED", 0.0), h.doubleChance(), h.trueStrikeChance(), h.fatalChance());
            found.add(new Row(0, 0, h.id(), h.name(), CLASSES.indexOf(h.heroClass()), h.level(), power));
        }
        found.sort(Comparator.comparingLong(Row::power).reversed().thenComparing(Comparator.comparingInt(Row::level).reversed())
                .thenComparingLong(Row::id));
        Map<Integer, Integer> places = new HashMap<>();
        for (int i = 0; i < found.size(); i++) {
            Row r = found.get(i);
            found.set(i, new Row(i + 1, places.merge(r.heroClass(), 1, Integer::sum), r.id(), r.name(), r.heroClass(), r.level(), r.power()));
        }
        rows = List.copyOf(found);
        readAt = now;
        return rows;
    }
}
