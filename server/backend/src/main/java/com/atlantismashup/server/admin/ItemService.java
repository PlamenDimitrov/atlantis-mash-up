package com.atlantismashup.server.admin;

import static org.springframework.http.HttpStatus.BAD_REQUEST;
import static org.springframework.http.HttpStatus.CONFLICT;
import static org.springframework.http.HttpStatus.NOT_FOUND;

import com.atlantismashup.server.admin.AdminModel.Carried;
import com.atlantismashup.server.admin.AdminModel.HeroClass;
import com.atlantismashup.server.admin.AdminModel.Item;
import com.atlantismashup.server.admin.AdminModel.ItemEdit;
import com.atlantismashup.server.admin.AdminModel.Slot;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

/**
 * Items and what heroes carry. The rules live here so the game can use the same ones later:
 * every owned item is an instance (table item_instance) with its own id; grade 0 items (the basic clothes) are never owned, every hero always wears them; an item fits only its own hero class.
 */
@Service
public class ItemService {

    /** The inventory grid: 7 cells wide (a phone shows them without sideways scrolling), 92 high (644 cells, as before). */
    static final int GRID_W = 7;
    static final int GRID_H = 92;
    private static final int VAULT_CAPACITY = 80;
    static final int IMAGE_MAX = 1024;
    static final int THUMB_MAX = 128;
    static final int UPLOAD_MAX = 6_000_000;

    private static final String COLUMNS = "id, code, name, description, hero_class, slot, grade, width, height, coalesce(extract(epoch from image_at) * 1000, 0)::bigint AS version";

    private final JdbcClient db;

    ItemService(JdbcClient db) {
        this.db = db;
    }

    List<Item> items() {
        return db.sql("SELECT " + COLUMNS + " FROM item ORDER BY hero_class NULLS LAST, slot, grade, id").query(ItemService::item).list();
    }

    Item item(int id) {
        return db.sql("SELECT " + COLUMNS + " FROM item WHERE id = ?").param(id).query(ItemService::item).optional()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "Item not found"));
    }

    Item edit(int id, ItemEdit edit) {
        require(db.sql("UPDATE item SET name = ?, description = ? WHERE id = ?")
                .params(edit.name().trim(), edit.description().trim(), id).update(), "Item");
        return item(id);
    }

    /** The picture, or null when the item has none yet. */
    byte[] picture(int id, boolean thumb) {
        item(id);
        return db.sql("SELECT " + (thumb ? "thumb" : "image") + " FROM item WHERE id = ?").param(id)
                .query((rs, n) -> rs.getBytes(1)).single();
    }

    /** Takes any PNG or JPEG, keeps it within 1024 px, and makes the 128 px thumbnail from it. */
    Item setPicture(int id, byte[] upload) {
        item(id);
        if (upload == null || upload.length == 0 || upload.length > UPLOAD_MAX) {
            throw new ResponseStatusException(BAD_REQUEST, "The picture must be a PNG or JPEG file up to 6 MB");
        }
        BufferedImage source;
        try {
            source = javax.imageio.ImageIO.read(new ByteArrayInputStream(upload));
        } catch (IOException e) {
            source = null;
        }
        if (source == null || source.getWidth() < 16 || source.getHeight() < 16) {
            throw new ResponseStatusException(BAD_REQUEST, "That is not a PNG or JPEG picture, or it is too small");
        }
        db.sql("UPDATE item SET image = ?, thumb = ?, image_at = now() WHERE id = ?")
                .params(png(fit(source, IMAGE_MAX)), png(fit(source, THUMB_MAX)), id).update();
        return item(id);
    }

    /** One item instance a hero owns, with the size and slot of its item type. */
    private record Row(long id, int itemId, boolean equipped, int quantity, Integer x, Integer y, int width, int height,
            Slot slot, boolean rare) {}

    public record VaultItem(long id, int itemId, int quantity, boolean stored, boolean rare) {}

    public List<VaultItem> vault(long heroId) {
        return db.sql("""
                SELECT id, item_id, quantity, stored, rare FROM item_instance
                WHERE hero_id = ? AND NOT equipped ORDER BY id""")
                .param(heroId).query(VaultItem.class).list();
    }

    /** 0 succeeded, 2 the destination is full, 3 the item is no longer available. */
    @Transactional
    public int vaultTransfer(long heroId, long instanceId, boolean deposit) {
        lockInventory(heroId);
        if (deposit) {
            long count = db.sql("SELECT count(*) FROM item_instance WHERE hero_id = ? AND stored")
                    .param(heroId).query(Long.class).single();
            if (count >= VAULT_CAPACITY) {
                return 2;
            }
            return db.sql("""
                    UPDATE item_instance SET stored = true, x = NULL, y = NULL
                    WHERE id = ? AND hero_id = ? AND NOT equipped AND NOT stored""")
                    .params(instanceId, heroId).update() == 1 ? 0 : 3;
        }
        int[] size = db.sql("""
                SELECT i.width, i.height FROM item_instance n JOIN item i ON i.id = n.item_id
                WHERE n.id = ? AND n.hero_id = ? AND n.stored""")
                .params(instanceId, heroId).query((rs, k) -> new int[] {rs.getInt(1), rs.getInt(2)})
                .optional().orElse(null);
        if (size == null) {
            return 3;
        }
        int[] at = freeSpot(rows(heroId), 0, size[0], size[1]);
        if (at == null) {
            return 2;
        }
        return db.sql("""
                UPDATE item_instance SET stored = false, x = ?, y = ? WHERE id = ? AND hero_id = ? AND stored""")
                .params(at[0], at[1], instanceId, heroId).update() == 1 ? 0 : 3;
    }

    private void lockInventory(long heroId) {
        db.sql("SELECT id FROM hero WHERE id = ? FOR UPDATE").param(heroId).query(Long.class).optional()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "Character not found"));
    }

    private List<Row> rows(long heroId) {
        return db.sql("""
                SELECT n.id, n.item_id, n.equipped, n.quantity, n.x, n.y, i.width, i.height, i.slot, n.rare
                FROM item_instance n JOIN item i ON i.id = n.item_id WHERE n.hero_id = ? AND NOT n.stored ORDER BY n.id""")
                .param(heroId).query((rs, k) -> new Row(rs.getLong("id"), rs.getInt("item_id"), rs.getBoolean("equipped"),
                        rs.getInt("quantity"), (Integer) rs.getObject("x"), (Integer) rs.getObject("y"),
                        rs.getInt("width"), rs.getInt("height"), Slot.valueOf(rs.getString("slot")), rs.getBoolean("rare"))).list();
    }

    /**
     * When the grid got narrower (16 to 7 wide), items lying outside it are taken up and put into the first free spots, one hero at a time.
     * Runs at every start and does nothing when every item is inside the grid.
     */
    @EventListener(ApplicationReadyEvent.class)
    @Transactional
    public void repackOutside() {
        List<Long> heroes = db.sql("""
                SELECT DISTINCT n.hero_id FROM item_instance n JOIN item i ON i.id = n.item_id
                WHERE NOT n.stored AND NOT n.equipped AND n.x IS NOT NULL AND (n.x + i.width > ? OR n.y + i.height > ?)""")
                .param(GRID_W).param(GRID_H).query(Long.class).list();
        for (long heroId : heroes) {
            while (true) {
                List<Row> all = rows(heroId);
                Row outside = all.stream().filter(r -> !r.equipped() && r.x() != null && outside(r)).findFirst().orElse(null);
                if (outside == null) {
                    break;
                }
                int[] spot = freeSpot(all, outside.id(), outside.width(), outside.height());
                if (spot == null) {
                    break;   // no room: the item stays where it is, outside the grid, until the hero makes room
                }
                db.sql("UPDATE item_instance SET x = ?, y = ? WHERE id = ?").param(spot[0]).param(spot[1]).param(outside.id()).update();
            }
        }
    }

    private static boolean outside(Row r) {
        return r.x() + r.width() > GRID_W || r.y() + r.height() > GRID_H;
    }

    /** Which grid cells the hero's items cover, leaving out one instance (the one being moved). */
    private static boolean[][] used(List<Row> rows, long except) {
        boolean[][] used = new boolean[GRID_H][GRID_W];
        for (Row r : rows) {
            if (!r.equipped() && r.x() != null && r.id() != except && !outside(r)) {
                for (int dy = 0; dy < r.height(); dy++) {
                    for (int dx = 0; dx < r.width(); dx++) {
                        used[r.y() + dy][r.x() + dx] = true;
                    }
                }
            }
        }
        return used;
    }

    /** The first free spot, rows from the top, left to right, for an item of this size; null when it does not fit. */
    private static int[] freeSpot(List<Row> rows, long except, int w, int h) {
        boolean[][] used = used(rows, except);
        for (int y = 0; y + h <= GRID_H; y++) {
            for (int x = 0; x + w <= GRID_W; x++) {
                if (fits(used, x, y, w, h)) {
                    return new int[] {x, y};
                }
            }
        }
        return null;
    }

    private static boolean fits(boolean[][] used, int x, int y, int w, int h) {
        for (int dy = 0; dy < h; dy++) {
            for (int dx = 0; dx < w; dx++) {
                if (used[y + dy][x + dx]) {
                    return false;
                }
            }
        }
        return true;
    }

    /** What the hero owns: every instance with its own id. Grade 0 is never in the list: it is always worn. */
    public List<Carried> carried(long heroId) {
        heroClass(heroId);
        return rows(heroId).stream()
                .map(r -> new Carried(r.id(), r.itemId(), r.equipped(), r.quantity(), r.x(), r.y(), r.rare())).toList();
    }

    /** A new instance of the item type in the hero's first free spot (potions join the stack they already have). */
    @Transactional
    public void give(long heroId, int itemId) {
        give(heroId, itemId, false);
    }

    /** The same, as a rare copy when asked for one (grade 1 gear only). */
    @Transactional
    public void give(long heroId, int itemId, boolean rare) {
        lockInventory(heroId);
        Item item = fits(heroId, itemId);
        if (item.grade() == 0) {
            throw new ResponseStatusException(BAD_REQUEST, item.name()
                    + " is grade 0: the basic clothes every hero always wears. They are not items a hero owns.");
        }
        List<Row> rows = rows(heroId);
        if (item.slot() == Slot.POTION) { // potions stack
            Row stack = rows.stream().filter(r -> r.itemId() == itemId).findFirst().orElse(null);
            if (stack != null) {
                db.sql("UPDATE item_instance SET quantity = LEAST(quantity + 1, 999) WHERE id = ?").param(stack.id()).update();
                return;
            }
        }
        int[] spot = freeSpot(rows, 0, item.width(), item.height());
        if (spot == null) {
            throw new ResponseStatusException(CONFLICT, "The inventory (" + GRID_W + "x" + GRID_H + ") has no room for "
                    + item.name() + " (" + item.width() + "x" + item.height() + ")");
        }
        db.sql("INSERT INTO item_instance (item_id, hero_id, x, y, rare) VALUES (?, ?, ?, ?, ?)")
                .params(itemId, heroId, spot[0], spot[1], rare && item.grade() == 1 && item.slot() != Slot.POTION).update();
    }

    /**
     * A piece of grade 1 gear of the hero's own class (any, or only the weapon; a rare copy or a plain one), put in the
     * inventory. Returns its item id, 0 when there is none, or -1 when the inventory has no room for it.
     */
    @Transactional
    public int giveGear(long heroId, boolean weaponOnly, boolean rare) {
        lockInventory(heroId);
        List<Integer> ids = db.sql("SELECT id FROM item WHERE hero_class = ? AND grade = 1 AND slot <> 'POTION'"
                        + (weaponOnly ? " AND slot = 'WEAPON'" : ""))
                .param(heroClass(heroId).name()).query(Integer.class).list();
        if (ids.isEmpty()) {
            return 0;
        }
        int id = ids.get(java.util.concurrent.ThreadLocalRandom.current().nextInt(ids.size()));
        Item item = item(id);
        if (freeSpot(rows(heroId), 0, item.width(), item.height()) == null) {
            return -1;
        }
        give(heroId, id, rare);
        return id;
    }

    public static final int RECYCLE_WHITE = 50, RECYCLE_RARE = 500;

    /** Recycles a piece of gear of the grid for gold (a rare one pays ten times a plain one); worn, stored and potions stay. */
    @Transactional
    public boolean recycle(long heroId, long instanceId) {
        lockInventory(heroId);
        Boolean rare = db.sql("""
                SELECT n.rare FROM item_instance n JOIN item i ON i.id = n.item_id
                WHERE n.id = ? AND n.hero_id = ? AND NOT n.equipped AND NOT n.stored AND i.grade > 0 AND i.slot <> 'POTION'""")
                .params(instanceId, heroId).query(Boolean.class).optional().orElse(null);
        if (rare == null || db.sql("DELETE FROM item_instance WHERE id = ?").param(instanceId).update() != 1) {
            return false;
        }
        int gold = rare ? RECYCLE_RARE : RECYCLE_WHITE;
        db.sql("UPDATE hero SET gold = least(gold + ?, 4000000000) WHERE id = ?").params(gold, heroId).update();
        return true;
    }

    @Transactional
    public void take(long heroId, long instanceId) {
        lockInventory(heroId);
        if (db.sql("UPDATE item_instance SET quantity = quantity - 1 WHERE id = ? AND hero_id = ? AND NOT stored AND quantity > 1")
                .params(instanceId, heroId).update() > 0) {
            return; // a stack of potions loses one
        }
        require(db.sql("DELETE FROM item_instance WHERE id = ? AND hero_id = ? AND NOT stored").params(instanceId, heroId).update(),
                "The hero does not have that item");
    }

    private Row row(List<Row> rows, long instanceId) {
        return rows.stream().filter(r -> r.id() == instanceId).findFirst()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "The hero does not have that item"));
    }

    /** Moves an item to another place in the grid: the whole item must lie inside it, on free cells. */
    @Transactional
    public void move(long heroId, long instanceId, int x, int y) {
        lockInventory(heroId);
        List<Row> rows = rows(heroId);
        Row row = row(rows, instanceId);
        if (row.equipped()) {
            throw new ResponseStatusException(BAD_REQUEST, "A worn item is not in the grid: take it off first");
        }
        if (x < 0 || y < 0 || x + row.width() > GRID_W || y + row.height() > GRID_H) {
            throw new ResponseStatusException(BAD_REQUEST, "The item does not fit there: the grid is " + GRID_W + " wide and " + GRID_H + " high");
        }
        if (!fits(used(rows, instanceId), x, y, row.width(), row.height())) {
            throw new ResponseStatusException(CONFLICT, "Another item is in the way");
        }
        db.sql("UPDATE item_instance SET x = ?, y = ? WHERE id = ?").params(x, y, instanceId).update();
    }

    /** Equipping puts the item on (it leaves the grid) and the item worn in its slot goes back to the grid. */
    @Transactional
    public void equip(long heroId, long instanceId, boolean on) {
        lockInventory(heroId);
        List<Row> rows = rows(heroId);
        Row row = row(rows, instanceId);
        Item item = item(row.itemId());
        if (on && item.slot() == Slot.POTION) {
            throw new ResponseStatusException(BAD_REQUEST, item.name() + " is used, not worn");
        }
        if (on == row.equipped()) {
            return;
        }
        if (on) {
            db.sql("UPDATE item_instance SET equipped = true, x = NULL, y = NULL WHERE id = ?").param(instanceId).update();
            for (Row old : rows) {
                if (old.equipped() && old.slot() == row.slot() && old.id() != instanceId) {
                    putBack(heroId, old.id());
                }
            }
        } else {
            putBack(heroId, instanceId);
        }
    }

    /** Takes every worn item off at once (test helper). Each goes to the first free spot; one that finds none stays on. */
    @Transactional
    public void unequipAll(long heroId) {
        lockInventory(heroId);
        for (Row worn : rows(heroId)) {
            if (!worn.equipped()) {
                continue;
            }
            List<Row> rows = rows(heroId);
            int[] spot = freeSpot(rows, worn.id(), worn.width(), worn.height());
            if (spot != null) {
                db.sql("UPDATE item_instance SET equipped = false, x = ?, y = ? WHERE id = ?")
                        .params(spot[0], spot[1], worn.id()).update();
            }
        }
    }

    private record Candidate(long id, boolean equipped, boolean rare, Slot slot, int grade, int power) {}

    /**
     * Puts the best item of every place on at once (test helper): the highest grade, then the most damage plus armor
     * (a rare counts one and a half times). What is worn stays on a tie. Only items of the hero's class.
     */
    @Transactional
    public void equipBest(long heroId) {
        lockInventory(heroId);
        String cls = heroClass(heroId).name();
        List<Candidate> all = db.sql("""
                SELECT n.id, n.equipped, n.rare, i.slot, i.grade, i.dmg + i.armor AS power
                FROM item_instance n JOIN item i ON i.id = n.item_id
                WHERE n.hero_id = ? AND NOT n.stored AND i.grade > 0 AND i.slot <> 'POTION'
                  AND (i.hero_class IS NULL OR i.hero_class = ?)""")
                .params(heroId, cls).query((rs, k) -> new Candidate(rs.getLong("id"), rs.getBoolean("equipped"),
                        rs.getBoolean("rare"), Slot.valueOf(rs.getString("slot")), rs.getInt("grade"), rs.getInt("power"))).list();
        java.util.Map<Slot, Candidate> best = new java.util.EnumMap<>(Slot.class);
        for (Candidate c : all) {
            Candidate now = best.get(c.slot());
            if (now == null || better(c, now)) {
                best.put(c.slot(), c);
            }
        }
        for (Candidate pick : best.values()) {
            if (!pick.equipped()) {
                equip(heroId, pick.id(), true);
            }
        }
    }

    private static boolean better(Candidate a, Candidate b) {
        int pa = a.power() * (a.rare() ? 3 : 2), pb = b.power() * (b.rare() ? 3 : 2);
        if (a.grade() != b.grade()) {
            return a.grade() > b.grade();
        }
        if (pa != pb) {
            return pa > pb;
        }
        return a.equipped() && !b.equipped();
    }

    /** Takes a worn item off: it goes to the first free spot, or the call fails when the grid has no room. */
    private void putBack(long heroId, long instanceId) {
        List<Row> rows = rows(heroId);
        Row row = row(rows, instanceId);
        int[] spot = freeSpot(rows, instanceId, row.width(), row.height());
        if (spot == null) {
            throw new ResponseStatusException(CONFLICT, "No room in the inventory to take it off");
        }
        db.sql("UPDATE item_instance SET equipped = false, x = ?, y = ? WHERE id = ?")
                .params(spot[0], spot[1], instanceId).update();
    }

    /** The item, if the hero's class can use it. */
    private Item fits(long heroId, int itemId) {
        HeroClass cls = heroClass(heroId);
        Item item = item(itemId);
        if (item.heroClass() != null && item.heroClass() != cls) {
            throw new ResponseStatusException(BAD_REQUEST, item.name() + " is for the " + item.heroClass().name().toLowerCase()
                    + ", this hero is a " + cls.name().toLowerCase());
        }
        return item;
    }

    private HeroClass heroClass(long heroId) {
        return db.sql("SELECT hero_class FROM hero WHERE id = ?").param(heroId)
                .query((rs, n) -> HeroClass.valueOf(rs.getString(1))).optional()
                .orElseThrow(() -> new ResponseStatusException(NOT_FOUND, "Character not found"));
    }

    private static BufferedImage fit(BufferedImage source, int max) {
        double scale = Math.min(1.0, (double) max / Math.max(source.getWidth(), source.getHeight()));
        int w = Math.max(1, (int) Math.round(source.getWidth() * scale));
        int h = Math.max(1, (int) Math.round(source.getHeight() * scale));
        BufferedImage out = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB);
        var g = out.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BICUBIC);
        g.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY);
        g.drawImage(source.getScaledInstance(w, h, java.awt.Image.SCALE_AREA_AVERAGING), 0, 0, null);
        g.dispose();
        return out;
    }

    private static byte[] png(BufferedImage image) {
        try (ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            javax.imageio.ImageIO.write(image, "png", out);
            return out.toByteArray();
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    private static void require(int changedRows, String what) {
        if (changedRows == 0) {
            throw new ResponseStatusException(NOT_FOUND, what.contains(" ") ? what : what + " not found");
        }
    }

    private static Item item(ResultSet rs, int row) throws SQLException {
        int grade = rs.getInt("grade");
        Slot slot = Slot.valueOf(rs.getString("slot"));
        String cls = rs.getString("hero_class");
        return new Item(rs.getInt("id"), rs.getString("code"), rs.getString("name"), rs.getString("description"),
                cls == null ? null : HeroClass.valueOf(cls), slot, grade, rs.getInt("width"), rs.getInt("height"),
                grade > 0 && slot != Slot.POTION, rs.getLong("version"));
    }
}
