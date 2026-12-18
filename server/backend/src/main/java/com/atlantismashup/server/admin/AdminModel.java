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

    enum HeroClass { RIFLE, MAGE, WARRIOR, MEDIC }

    record GameMap(int id, String name) {}

    record Meta(List<GameMap> maps, HeroClass[] heroClasses, int maxHeroes) {}

    /** online is null when the hero is not in the world, else "UDP" or "TCP". */
    record Hero(long id, long accountId, int slot, String name, HeroClass heroClass, int mapId, int tileX, int tileY, int level,
            String online) {}

    record User(long id, String username, Instant createdAt, List<Hero> heroes) {}

    record NewUser(
            @NotNull @Pattern(regexp = "[A-Za-z0-9_]{3,20}", message = "must be 3-20 letters, digits or _") String username,
            @NotNull @Size(min = 4, max = 64, message = "must be 4-64 characters") String password) {}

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

    static final int MAX_BOTS = 1000;

    /** mapId null spreads the bots over all maps. */
    record NewBots(@NotNull @Min(1) @Max(200) Integer count, Integer mapId) {}

    record BotIds(@NotNull @Size(min = 1, message = "choose at least one") List<Long> ids) {}

    private AdminModel() {}
}
