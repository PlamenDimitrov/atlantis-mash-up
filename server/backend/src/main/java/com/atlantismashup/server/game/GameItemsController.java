package com.atlantismashup.server.game;

import java.time.Duration;
import java.util.List;
import org.springframework.http.CacheControl;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

/**
 * What every item is called and looks like, for the client's inventory window. Public and read-only: it holds no
 * hero data (what a hero carries comes over the game connection). Plain HTTP is acceptable only on this PC.
 */
@RestController
class GameItemsController {

    record ItemInfo(int id, String name, String slot, String heroClass, int grade, int width, int height, long picture, int dmg, int armor) {}

    private final JdbcClient db;
    private final com.atlantismashup.server.admin.ItemService items;

    GameItemsController(JdbcClient db, com.atlantismashup.server.admin.ItemService items) {
        this.db = db;
        this.items = items;
    }

    /** What each upgrade level costs and its chance, for the upgrade window. */
    @GetMapping("/game/api/upgrades")
    List<com.atlantismashup.server.admin.ItemService.UpgradeStep> upgrades() {
        return items.upgradeSteps();
    }

    @GetMapping("/game/api/items")
    List<ItemInfo> items() {
        return db.sql("""
                SELECT id, name, slot, hero_class, grade, width, height, dmg, armor,
                       coalesce(extract(epoch from image_at) * 1000, 0)::bigint AS picture FROM item ORDER BY id""")
                .query((rs, n) -> new ItemInfo(rs.getInt("id"), rs.getString("name"), rs.getString("slot"),
                        rs.getString("hero_class"), rs.getInt("grade"), rs.getInt("width"), rs.getInt("height"),
                        rs.getLong("picture"), rs.getInt("dmg"), rs.getInt("armor"))).list();
    }

    @GetMapping("/game/api/items/{id}/thumb")
    ResponseEntity<byte[]> thumb(@PathVariable int id) {
        byte[] png = db.sql("SELECT thumb FROM item WHERE id = ?").param(id).query((rs, n) -> rs.getBytes(1)).optional()
                .orElse(null);
        return png == null ? ResponseEntity.notFound().build()
                : ResponseEntity.ok().contentType(MediaType.IMAGE_PNG).cacheControl(CacheControl.maxAge(Duration.ofHours(1))).body(png);
    }
}
