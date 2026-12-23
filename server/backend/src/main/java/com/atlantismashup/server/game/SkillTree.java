package com.atlantismashup.server.game;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * The skill trees: what every place of them is (public, for the client's menu) and the rules for spending points. The world
 * calls raise and reset on the database thread. One point a level from level 2; the class's own skill starts at rank 1 free.
 */
@Component
@RestController
class SkillTree {

    static final int RESET_GOLD = 500;

    /** One place of a tree. ranks: what each rank does, as text the menu shows as it is. */
    record Place(int id, String name, String heroClass, String branchName, int branch, int spot, boolean active, String about,
            String icon, int parentA, int parentB, int branchPoints, boolean starting, List<String> ranks) {}

    private record Row(int skillId, int cooldownMs, BigDecimal damageMultiplier, int radius, int bounces, int bouncePercent,
            BigDecimal effectValue, String effectText) {}

    private record Wanted(int branch, int parentA, int parentB, int branchPoints, int level, int rank, int highest, int spent,
            int inBranch, boolean open) {}

    private final JdbcClient db;

    SkillTree(JdbcClient db) {
        this.db = db;
    }

    @GetMapping("/game/api/skills")
    List<Place> places() {
        Map<Integer, List<String>> ranks = db.sql("""
                SELECT r.skill_id, r.cooldown_ms, r.damage_multiplier, r.effect_radius_centitiles AS radius, r.bounces, r.bounce_percent,
                       r.effect_value, s.effect_text
                FROM skill_rank r JOIN skill_definition s ON s.id = r.skill_id ORDER BY r.skill_id, r.rank""")
                .query(Row.class).list().stream()
                .collect(Collectors.groupingBy(Row::skillId, Collectors.mapping(SkillTree::text, Collectors.toList())));
        return db.sql("""
                SELECT s.*, b.name AS branch_name FROM skill_definition s
                JOIN skill_branch b ON b.hero_class = s.hero_class AND b.branch = s.branch ORDER BY s.hero_class, s.branch, s.spot""")
                .query((rs, n) -> new Place(rs.getInt("id"), rs.getString("name"), rs.getString("hero_class"), rs.getString("branch_name"),
                        rs.getInt("branch"), rs.getInt("spot"), rs.getString("effect") == null && "ACTIVE".equals(rs.getString("kind")),
                        rs.getString("about"), rs.getString("effect") == null ? rs.getString("code") : rs.getString("effect").toLowerCase(),
                        rs.getInt("parent_a"), rs.getInt("parent_b"), rs.getInt("branch_points"), rs.getBoolean("starting"),
                        ranks.getOrDefault(rs.getInt("id"), List.of()))).list();
    }

    private static String text(Row r) {
        if (r.effectText() != null) {
            return r.effectText().replace("{v}", r.effectValue().stripTrailingZeros().toPlainString());
        }
        List<String> parts = new ArrayList<>();
        if (r.bounces() > 0) {
            parts.add(r.bounces() + (r.bounces() == 1 ? " bounce" : " bounces") + ", each " + r.bouncePercent() + " % of a hit");
        } else {
            parts.add("Damage x" + r.damageMultiplier().stripTrailingZeros().toPlainString());
            parts.add("Cooldown " + BigDecimal.valueOf(r.cooldownMs(), 3).stripTrailingZeros().toPlainString() + " s");
        }
        parts.add("Reach " + BigDecimal.valueOf(r.radius(), 2).setScale(1, java.math.RoundingMode.HALF_UP).toPlainString() + " tiles");
        return String.join("\n", parts);
    }

    /** Spends one point. 0: done, 1: no point, 2: locked (or not of this class), 3: highest rank. */
    @Transactional
    public int raise(long heroId, int skillId) {
        db.sql("SELECT id FROM hero WHERE id = ? FOR UPDATE").param(heroId).query(Long.class).optional();
        Wanted w = db.sql("""
                WITH mine AS (SELECT s.branch, s.spot, k.skill_id, k.rank, k.rank - s.starting::int AS paid
                              FROM hero_skill k JOIN skill_definition s ON s.id = k.skill_id WHERE k.hero_id = :hero)
                SELECT s.branch, coalesce(s.parent_a, 0) AS parent_a, coalesce(s.parent_b, 0) AS parent_b, s.branch_points, h.level,
                       coalesce((SELECT rank FROM mine WHERE skill_id = s.id), 0)::int AS rank,
                       (SELECT max(rank) FROM skill_rank WHERE skill_id = s.id)::int AS highest,
                       coalesce((SELECT sum(paid) FROM mine), 0)::int AS spent,
                       coalesce((SELECT sum(paid) FROM mine WHERE branch = s.branch), 0)::int AS in_branch,
                       (s.parent_a IS NULL OR EXISTS (SELECT 1 FROM mine WHERE branch = s.branch AND spot IN (s.parent_a, s.parent_b))) AS open
                FROM skill_definition s JOIN hero h ON h.hero_class = s.hero_class
                WHERE h.id = :hero AND s.id = :skill AND s.branch IS NOT NULL""")
                .param("hero", heroId).param("skill", skillId).query(Wanted.class).optional().orElse(null);
        if (w == null || !w.open() || w.inBranch() < w.branchPoints()) {
            return 2;
        }
        if (w.rank() >= w.highest()) {
            return 3;
        }
        if (w.level() - 1 - w.spent() < 1) {
            return 1;
        }
        db.sql("INSERT INTO hero_skill (hero_id, skill_id, rank) VALUES (?, ?, ?) "
                + "ON CONFLICT (hero_id, skill_id) DO UPDATE SET rank = EXCLUDED.rank").params(heroId, skillId, w.rank() + 1).update();
        return 0;
    }

    /** Gives every spent point back for gold. 0: done, 4: not enough gold, 5: nothing was spent. */
    @Transactional
    public int reset(long heroId) {
        boolean spent = db.sql("SELECT EXISTS (SELECT 1 FROM hero_skill k JOIN skill_definition s ON s.id = k.skill_id "
                + "WHERE k.hero_id = ? AND k.rank > s.starting::int)").param(heroId).query(Boolean.class).single();
        if (!spent) {
            return 5;
        }
        if (db.sql("UPDATE hero SET gold = gold - ? WHERE id = ? AND gold >= ?").params(RESET_GOLD, heroId, RESET_GOLD).update() == 0) {
            return 4;
        }
        db.sql("DELETE FROM hero_skill k USING skill_definition s WHERE s.id = k.skill_id AND k.hero_id = ? AND NOT s.starting").param(heroId).update();
        db.sql("UPDATE hero_skill SET rank = 1 WHERE hero_id = ?").param(heroId).update();
        return 0;
    }
}
