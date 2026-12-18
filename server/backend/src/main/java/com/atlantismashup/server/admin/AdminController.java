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
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.http.HttpStatus;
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

    AdminController(AdminService service) {
        this.service = service;
    }

    @GetMapping("/meta")
    Meta meta() {
        return new Meta(service.maps(), HeroClass.values(), AdminModel.MAX_HEROES);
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
