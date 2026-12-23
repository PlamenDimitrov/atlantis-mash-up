package com.atlantismashup.server.admin;

import static org.springframework.http.HttpStatus.BAD_REQUEST;
import static org.springframework.http.HttpStatus.NOT_FOUND;

import java.math.BigDecimal;
import java.util.List;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

/** The skills there are, and the rules for what a hero has learned. The admin page only lists them so far. */
@Service
public class SkillService {

    private final JdbcClient db;

    SkillService(JdbcClient db) {
        this.db = db;
    }

    public record Rank(int rank, int cooldownMs, BigDecimal damageMultiplier, int castRangeCentitiles,
            int effectRadiusCentitiles, int bounces, int bouncePercent, List<String> heroes) {}

    public record Skill(int id, String code, String name, String heroClass, String kind, List<Rank> ranks) {}

    /** Every skill with its ranks, and the names of the heroes standing at each rank. */
    List<Skill> skills() {
        return db.sql("SELECT id, code, name, hero_class, kind FROM skill_definition ORDER BY id")
                .query((rs, n) -> new Skill(rs.getInt("id"), rs.getString("code"), rs.getString("name"),
                        rs.getString("hero_class"), rs.getString("kind"), ranks(rs.getInt("id")))).list();
    }

    private List<Rank> ranks(int skillId) {
        return db.sql("SELECT * FROM skill_rank WHERE skill_id = ? ORDER BY rank").param(skillId)
                .query((rs, n) -> new Rank(rs.getInt("rank"), rs.getInt("cooldown_ms"), rs.getBigDecimal("damage_multiplier"),
                        rs.getInt("cast_range_centitiles"), rs.getInt("effect_radius_centitiles"), rs.getInt("bounces"), rs.getInt("bounce_percent"),
                        db.sql("""
                                SELECT h.name FROM hero_skill k JOIN hero h ON h.id = k.hero_id
                                WHERE k.skill_id = ? AND k.rank = ? ORDER BY h.name""")
                                .params(skillId, rs.getInt("rank")).query(String.class).list()))
                .list();
    }

    /** Teaches the skill, or changes the rank of one already learned. The skill must be for the hero's class. */
    @Transactional
    public void grant(long heroId, int skillId, int rank) {
        String heroClass = db.sql("SELECT hero_class FROM hero WHERE id = ?").param(heroId).query(String.class).optional()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "Character not found"));
        String skillClass = db.sql("SELECT hero_class FROM skill_definition WHERE id = ?").param(skillId)
                .query(String.class).optional()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "Skill not found"));
        if (!heroClass.equals(skillClass)) {
            throw new ResponseStatusException(BAD_REQUEST,
                    "That skill is for the " + skillClass.toLowerCase() + ", this hero is a " + heroClass.toLowerCase());
        }
        boolean exists = db.sql("SELECT EXISTS (SELECT 1 FROM skill_rank WHERE skill_id = ? AND rank = ?)")
                .params(skillId, rank).query(Boolean.class).single();
        if (!exists) {
            throw new ResponseStatusException(BAD_REQUEST, "The skill has no rank " + rank);
        }
        db.sql("""
                INSERT INTO hero_skill (hero_id, skill_id, rank) VALUES (?, ?, ?)
                ON CONFLICT (hero_id, skill_id) DO UPDATE SET rank = EXCLUDED.rank""")
                .params(heroId, skillId, rank).update();
    }
}
