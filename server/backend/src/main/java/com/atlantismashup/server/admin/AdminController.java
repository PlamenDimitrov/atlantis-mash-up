package com.atlantismashup.server.admin;

import com.atlantismashup.server.admin.AdminModel.BotIds;
import com.atlantismashup.server.admin.AdminModel.Hero;
import com.atlantismashup.server.admin.AdminModel.HeroClass;
import com.atlantismashup.server.admin.AdminModel.Meta;
import com.atlantismashup.server.admin.AdminModel.NewBots;
import com.atlantismashup.server.admin.AdminModel.NewHero;
import com.atlantismashup.server.admin.AdminModel.NewUser;
import com.atlantismashup.server.admin.AdminModel.Position;
import com.atlantismashup.server.admin.AdminModel.User;
import jakarta.validation.Valid;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** Admin API. It has no login yet: application.yaml keeps it on this PC only. */
@RestController
@RequestMapping("/admin/api")
class AdminController {

    private final AdminService service;
    private final ItemService items;
    private final com.atlantismashup.server.game.WalkMaps walkMaps;

    private final SkillService skills;

    AdminController(AdminService service, ItemService items, SkillService skills,
            com.atlantismashup.server.game.WalkMaps walkMaps) {
        this.skills = skills;
        this.walkMaps = walkMaps;
        this.service = service;
        this.items = items;
    }

    @GetMapping("/meta")
    Meta meta() {
        return new Meta(service.maps(), HeroClass.values(), AdminModel.MAX_HEROES, ItemService.GRID_W, ItemService.GRID_H);
    }

    @GetMapping("/skills")
    List<SkillService.Skill> skills() {
        return skills.skills();
    }

    @GetMapping("/mobs")
    List<AdminModel.Mob> mobs() {
        return service.mobs();
    }

    @GetMapping("/world")
    AdminModel.WorldView world(@org.springframework.web.bind.annotation.RequestParam(required = false) Integer mapId) {
        return service.worldView(mapId);
    }

    /** The map's 65536 tile bytes (row y * 256 + x, y up): 1 safe, 2 wall, 4 blocked, 8 low ground. */
    @GetMapping(value = "/maps/{id}/walkmap", produces = MediaType.APPLICATION_OCTET_STREAM_VALUE)
    ResponseEntity<byte[]> walkmap(@PathVariable int id) {
        byte[] tiles = walkMaps.tiles(id);
        return tiles == null ? ResponseEntity.notFound().build()
                : ResponseEntity.ok().cacheControl(CacheControl.maxAge(Duration.ofMinutes(10))).body(tiles);
    }

    @GetMapping("/users")
    List<User> users() {
        return service.users();
    }

    @PostMapping("/users")
    @ResponseStatus(HttpStatus.CREATED)
    Map<String, Long> addUser(@Valid @RequestBody NewUser user) {
        return Map.of("id", service.addUser(user));
    }

    @PutMapping("/users/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void editUser(@PathVariable long id, @Valid @RequestBody AdminModel.UserEdit edit) {
        service.editUser(id, edit);
    }

    @DeleteMapping("/users/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void deleteUser(@PathVariable long id) {
        service.deleteUser(id);
    }

    @PostMapping("/users/{id}/characters")
    @ResponseStatus(HttpStatus.CREATED)
    Hero addHero(@PathVariable long id, @Valid @RequestBody NewHero hero) {
        return service.addHero(id, hero);
    }

    @PutMapping("/characters/{id}/position")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void moveHero(@PathVariable long id, @Valid @RequestBody Position to) {
        service.moveHero(id, to);
    }

    @PutMapping("/characters/{id}/stats")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void stats(@PathVariable long id, @Valid @RequestBody AdminModel.Stats stats) {
        service.setStats(id, stats);
    }

    @GetMapping("/characters/{id}/items")
    List<AdminModel.Carried> carried(@PathVariable long id) {
        return items.carried(id);
    }

    @PostMapping("/characters/{id}/items")
    @ResponseStatus(HttpStatus.CREATED)
    void give(@PathVariable long id, @Valid @RequestBody AdminModel.Give give) {
        items.give(id, give.itemId(), Boolean.TRUE.equals(give.rare()), give.count() == null ? 1 : give.count());
    }

    @DeleteMapping("/characters/{id}/items/{instanceId}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void take(@PathVariable long id, @PathVariable long instanceId) {
        items.take(id, instanceId);
    }

    @PutMapping("/characters/{id}/items/{instanceId}/equipped")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void equip(@PathVariable long id, @PathVariable long instanceId, @Valid @RequestBody AdminModel.Equip equip) {
        items.equip(id, instanceId, !equip.equipped() ? ItemService.OFF
                : Boolean.TRUE.equals(equip.secondHand()) ? ItemService.ON_SECOND_HAND : ItemService.ON);
    }

    @PutMapping("/characters/{id}/items/{instanceId}/position")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void move(@PathVariable long id, @PathVariable long instanceId, @Valid @RequestBody AdminModel.Cell to) {
        items.move(id, instanceId, to.x(), to.y());
    }

    @GetMapping("/items")
    List<AdminModel.Item> items() {
        return items.items();
    }

    @PutMapping("/items/{id}")
    AdminModel.Item editItem(@PathVariable int id, @Valid @RequestBody AdminModel.ItemEdit edit) {
        return items.edit(id, edit);
    }

    @GetMapping("/items/{id}/thumb")
    ResponseEntity<byte[]> thumb(@PathVariable int id) {
        return picture(items.picture(id, true));
    }

    @GetMapping("/items/{id}/image")
    ResponseEntity<byte[]> image(@PathVariable int id) {
        return picture(items.picture(id, false));
    }

    /** The body is the picture file itself (PNG or JPEG). */
    @PutMapping(value = "/items/{id}/image", consumes = MediaType.ALL_VALUE)
    AdminModel.Item setImage(@PathVariable int id, @RequestBody byte[] file) {
        return items.setPicture(id, file);
    }

    private static ResponseEntity<byte[]> picture(byte[] bytes) {
        if (bytes == null) {
            return ResponseEntity.notFound().build();
        }
        // The page asks with ?v=<version>, so a new picture has a new address and the old one can be kept for long.
        return ResponseEntity.ok().contentType(MediaType.IMAGE_PNG).cacheControl(CacheControl.maxAge(Duration.ofDays(30)))
                .body(bytes);
    }

    @PostMapping("/characters/{id}/reset")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void resetHero(@PathVariable long id) {
        service.resetHero(id);
    }

    @PostMapping("/characters/{id}/reset-stones")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void resetStones(@PathVariable long id) {
        service.resetStones(id);
    }

    @DeleteMapping("/characters/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void deleteHero(@PathVariable long id) {
        service.deleteHero(id);
    }

    @GetMapping("/bots")
    List<Hero> bots() {
        return service.bots();
    }

    @PostMapping("/bots")
    @ResponseStatus(HttpStatus.CREATED)
    Map<String, Integer> addBots(@Valid @RequestBody NewBots wanted) {
        return Map.of("count", service.addBots(wanted));
    }

    @PostMapping("/bots/delete")
    Map<String, Integer> deleteBots(@Valid @RequestBody BotIds chosen) {
        return Map.of("count", service.deleteBots(chosen.ids()));
    }

    @DeleteMapping("/bots")
    Map<String, Integer> deleteAllBots() {
        return Map.of("count", service.deleteAllBots());
    }

    @ExceptionHandler
    ProblemDetail invalid(MethodArgumentNotValidException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, e.getBindingResult().getFieldErrors().stream()
                .map(f -> f.getField() + " " + f.getDefaultMessage()).collect(Collectors.joining(", ")));
    }

    @ExceptionHandler
    ProblemDetail failed(ResponseStatusException e) {
        return e.getBody();
    }
}
