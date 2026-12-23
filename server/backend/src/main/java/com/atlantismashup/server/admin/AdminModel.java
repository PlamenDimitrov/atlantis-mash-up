package com.atlantismashup.server.admin;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.time.Instant;
import java.util.List;

/** What the admin page sends and receives. Password hashes never leave the server. */
final class AdminModel {

    static final int MAX_HEROES = 5;

    enum HeroClass {
        RIFLE, MAGE, WARRIOR, MEDIC;

        /** The map its quest line starts on: Water City for the Rifle and the Mage, Land City for the others. */
        int home() {
            return this == RIFLE || this == MAGE ? 2 : 1;
        }
    }

    /** land: it has a walk map. A map without one is only planned. */
    record GameMap(int id, String name, int firstLevel, boolean land) {}

    record Meta(List<GameMap> maps, HeroClass[] heroClasses, int maxHeroes, int inventoryWidth, int inventoryHeight) {}

    /** online is null when the hero is not in the world, else "UDP" or "TCP". */
    record Hero(long id, long accountId, int slot, String name, HeroClass heroClass, int mapId, int tileX, int tileY, int level,
            int hp, int maxHp, int mana, int maxMana, int strength, int agility, int energy, String online,
            int stonesToday, int stonesADay,
            double doubleChance, double trueStrikeChance, double fatalChance) {} // chances in percent

    record Stats(
            @Min(1) @Max(999) Integer level,
            @NotNull @Min(1) @Max(100000) Integer maxHp,
            @NotNull @Min(0) Integer hp,
            @NotNull @Min(0) @Max(100000) Integer maxMana,
            @NotNull @Min(0) Integer mana,
            @Min(0) @Max(65000) Integer strength,
            @Min(0) @Max(65000) Integer agility,
            @Min(0) @Max(65000) Integer energy,
            @Min(0) @Max(100) Double doubleChance,
            @Min(0) @Max(100) Double trueStrikeChance,
            @Min(0) @Max(100) Double fatalChance) {} // level, attributes and chances (percent) unchanged when left out

    enum Slot { HELM, ARMOR, GLOVES, PANTS, BOOTS, WEAPON, OFFHAND, POTION, UPGRADE }

    /**
     * heroClass is null when every hero can use the item (potions). Grade 0 is the basic clothes under the gear: listed,
     * but never equipped. Width and height are the cells the item takes in the inventory grid.
     */
    record Item(int id, String code, String name, String description, HeroClass heroClass, Slot slot, int grade,
            int width, int height, boolean equippable, long imageVersion) {}

    record ItemEdit(
            @NotNull @Size(min = 1, max = 40, message = "must be 1-40 characters") String name,
            @NotNull @Size(max = 300, message = "must be at most 300 characters") String description) {}

    /** One item a hero carries. */
    /** x and y are the top left cell in the inventory grid; null while the item is worn. */
    record Carried(long id, int itemId, boolean equipped, int quantity, Integer x, Integer y, boolean rare, boolean secondHand, int plus) {}

    record Cell(@NotNull @Min(0) @Max(15) Integer x, @NotNull @Min(0) @Max(39) Integer y) {}

    /** count: how many, for items that stack. */
    record Give(@NotNull Integer itemId, Boolean rare, @Min(1) @Max(999) Integer count) {}

    record Equip(@NotNull Boolean equipped, Boolean secondHand) {}

    record User(long id, String username, Instant createdAt, List<Hero> heroes) {}

    record NewUser(
            @NotNull @Pattern(regexp = "[A-Za-z0-9_]{3,20}", message = "must be 3-20 letters, digits or _") String username,
            @NotNull @Size(min = 4, max = 64, message = "must be 4-64 characters") String password) {}

    /** password null or empty keeps the one the user has. */
    record UserEdit(
            @NotNull @Pattern(regexp = "[A-Za-z0-9_]{3,20}", message = "must be 3-20 letters, digits or _") String username,
            @Size(max = 64, message = "must be at most 64 characters") String password) {}

    record NewHero(
            @NotNull @Pattern(regexp = "[A-Za-z0-9]{3,16}", message = "must be 3-16 letters or digits") String name,
            @NotNull HeroClass heroClass,
            @NotNull Integer mapId,
            @NotNull @Min(0) @Max(255) Integer tileX,
            @NotNull @Min(0) @Max(255) Integer tileY,
            @Min(1) @Max(999) Integer level) {} // 1 when left out

    record Position(
            @NotNull Integer mapId,
            @NotNull @Min(0) @Max(255) Integer tileX,
            @NotNull @Min(0) @Max(255) Integer tileY,
            @Min(1) @Max(999) Integer level) {} // unchanged when left out

    /** A kind of monster with its spawn area; alive and total count the ones standing in the world now. */
    record Mob(int id, String code, String name, String region, int level, int maxHp, int armor, int dmgMin, int dmgMax,
            int hitChance, int attackSpeed, int attackRange, int mapId, int spawnX, int spawnY, int spawnRadius, int spawnCount, int respawnSeconds,
            int goldMax, int expReward, int tier, int alive) {}

    /** Somebody standing on a map: kind is "ONLINE" (a player), "BOT" or "OFFLINE" (a hero nobody plays). */
    record Figure(long id, String name, HeroClass heroClass, int mapId, int x, int y, String kind) {}

    record MobFigure(long id, int typeId, int mapId, int x, int y, int hp, int maxHp, boolean alive) {}

    record WorldView(List<Figure> heroes, List<MobFigure> mobs, List<com.atlantismashup.server.game.World.SpotLive> spots) {}

    static final int MAX_BOTS = 1000;

    /** mapId null spreads the bots over all maps. */
    record NewBots(@NotNull @Min(1) @Max(200) Integer count, Integer mapId) {}

    record BotIds(@NotNull @Size(min = 1, message = "choose at least one") List<Long> ids) {}

    private AdminModel() {}
}
