package com.atlantismashup.server.game;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Every monster with its spells, for the boss book of the game. The same for everyone, and only what a player may know. */
@RestController
class MonsterBookController {
    record Monster(int id, String name, int mapId, int tier, int level, int health, int armor, int magicArmor, int dmgMin, int dmgMax,
            int range, int count, int respawnSeconds, List<HeroStore.MobSpell> spells) {}

    private final List<Monster> monsters;       // the world reads them once at the start too

    MonsterBookController(HeroStore store) {
        Map<Integer, List<HeroStore.MobSpell>> spells = store.mobSpells().stream().collect(Collectors.groupingBy(HeroStore.MobSpell::mobId));
        Map<Integer, Integer> counts = store.mobSpots().stream()
                .collect(Collectors.groupingBy(HeroStore.MobSpot::mobId, Collectors.summingInt(HeroStore.MobSpot::count)));
        monsters = store.mobTypes().stream().filter(m -> counts.getOrDefault(m.id(), 0) > 0)
                .sorted(java.util.Comparator.comparingInt(HeroStore.MobType::level))
                .map(m -> new Monster(m.id(), m.name(), m.mapId(), m.tier(), m.level(), m.maxHp(), m.armor(), m.magicArmor(), m.dmgMin(), m.dmgMax(),
                        m.attackRange(), counts.get(m.id()), m.respawnSeconds(), spells.getOrDefault(m.id(), List.of()))).toList();
    }

    @GetMapping("/game/api/monsters")
    List<Monster> monsters() {
        return monsters;
    }
}
