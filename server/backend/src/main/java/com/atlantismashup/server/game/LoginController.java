package com.atlantismashup.server.game;

import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** Game login. Plain HTTP is acceptable only because the server listens on this PC alone. */
@RestController
class LoginController {

    record Login(String username, String password) {}

    record Hero(long id, int slot, String name, String heroClass, int level, int mapId) {}

    /** The key is text: not every JSON reader keeps all 64 bits of a number. */
    record Entry(String sessionKey, int udpPort, int version, List<Hero> heroes, List<HeroStore.Quest> quests,
            List<HeroStore.TeleportMap> teleports) {}

    private final HeroStore store;
    private final World world;
    private final int udpPort;
    private final BCryptPasswordEncoder passwords = new BCryptPasswordEncoder(12);
    private final String dummyHash = passwords.encode("no such user");

    LoginController(HeroStore store, World world, @Value("${game.udp-port}") int udpPort) {
        this.store = store;
        this.world = world;
        this.udpPort = udpPort;
    }

    @PostMapping("/game/api/login")
    Entry login(@RequestBody Login login) {
        HeroStore.Account account = login.username() == null ? null : store.account(login.username());
        String password = login.password() == null ? "" : login.password();
        // Checked even for an unknown name, so the answer time does not reveal which names exist.
        boolean ok = password.length() <= 64
                && passwords.matches(password, account == null ? dummyHash : account.passwordHash());
        if (account == null || !ok) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Wrong username or password");
        }
        List<Hero> heroes = store.heroes(account.id()).stream()
                .map(h -> {
                    World.Live live = world.online().get(h.id()); // newer than the database
                    return new Hero(h.id(), h.slot(), h.name(), h.heroClass(), h.level(),
                            live == null ? h.mapId() : live.mapId());
                }).toList();
        long key = world.issueKey(account.id()).join();
        return new Entry(Long.toUnsignedString(key), udpPort, Protocol.VERSION, heroes, world.quests(), world.teleports());
    }
}
