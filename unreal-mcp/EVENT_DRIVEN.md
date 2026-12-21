# Event-driven gameplay: how the hero animation works

Rule for this project: **gameplay logic runs on events, not on a per-frame Tick.**
Tick is allowed only for purely visual, client-side work (camera follow, UI smoothing).

## What we changed

1. **Removed the per-frame Tick from the player.**
   `BP_TopDownCharacter` used a `ReceiveTick` that checked speed every frame and switched
   the animation clip. That event is deleted, and its `bIsRunning` flag is no longer used.

2. **Locomotion is an Animation Blueprint state machine.**
   `Content/Characters/RifleMale/ABP_RifleMale`:
   - State **Idle** plays `rifle_male_idle_v2_Anim`.
   - State **Run** plays `rifle_male_run_v2_Anim`.
   - State **AimIdle** plays `rifle_male_aim_v2_Anim`.
   - State **AimRun** plays `rifle_male_aim_run_v2_Anim`.
   - The aim states follow the bool `bIsAiming`, set by the event `ToggleAim` on `BP_TopDownCharacter`.
   - Transition Idle -> Run when horizontal speed > 5 (`PropertyAccess|TryGetPawnOwner.GetVelocity`).
   - Transition Run -> Idle when horizontal speed < 5. Both use a 0.15 s crossfade.

3. **The player mesh uses that Animation Blueprint.**
   `BP_TopDownCharacter` > Mesh: animation mode `Use Animation Blueprint`, anim class `ABP_RifleMale`.

4. **Navigation volume added to the level.**
   `L_LandCity` had no `NavMeshBoundsVolume`, so click-to-move had no path. A volume now
   covers the ground (128 x 128 x 4 scale).

## What is event-driven and what is not

| Part | How it runs | Event-driven? |
|---|---|---|
| Choosing Idle or Run | Animation Blueprint transition rule | Yes in our code: no Tick. The engine evaluates transition rules each frame, as it does for all animation. |
| Click to move | Input event `IA_SetDestination_Click` (Started / Triggered / Completed) | Yes |
| 8-direction movement | `StepNext` runs once per tile; rules in [movement](../architecture/game-mechanics/movement/README.md) | Yes |
| On-screen joystick (`BP_AimHUD`, `DrawStick`) | Drawn and read every frame; calls the controller | **No.** Input and drawing only |
| Destination marker | `MoveTo` removes the previous marker and places the new one on the tile | Yes |
| Test AIM button and zoom slider (`BP_AimHUD`) | `ReceiveDrawHUD` draws them and checks the mouse every frame | **No.** Temporary test button; replace with a widget click event |
| Damage, skills, death (future) | Server events (not built yet) | Yes, by design |
| Move started / move ended events | Not built yet | **Next step.** Planned: controller sends "started moving" on click; navigation "move completed" event sends "stopped". |

Caveat: the animation engine itself updates poses every frame. That's unavoidable in Unreal and not gameplay
logic. Gameplay decisions (who hits whom, cooldowns, deaths) must stay in events or timers.

## How it was achieved (steps, in order)

1. Diagnosed the legs by checking the clip directly through the editor. The clip was 10.4 s long with the leg motion in the first second, so it looked frozen. Fixed the exporter (`build_rifle_male.py`) to write each clip's real length: run 0.96 s, idle 1.96 s.
2. Confirmed click-to-move had no navigation data and added the navmesh volume.
3. Created the Animation Blueprint through Python (`AnimBlueprintFactory`, target skeleton `rifle_male_LOD0_Skeleton`).
4. Wrote the state machine through the Animation Blueprint DSL tool (`AnimBlueprintToolset.AnimBlueprintDslToolset`), with the states, the transitions, and the speed rules.
5. Pointed the player mesh at the Animation Blueprint and deleted the Tick graph.
6. Compiled and saved the Blueprints and the level; tested in Play (legs move while walking).

## Files

- Animation graph source written through MCP: [abp_locomotion.dsl](abp_locomotion.dsl)
- MCP commands that worked: [README.md](README.md)
