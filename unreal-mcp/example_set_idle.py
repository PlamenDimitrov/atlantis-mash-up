import unreal

# Sets the placed SK_RifleMale actor to play rifle_male_idle on loop (single-node mode).
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = [a for a in sub.get_all_level_actors() if a.get_actor_label() == "SK_RifleMale"][0]
comp = actor.get_component_by_class(unreal.SkeletalMeshComponent)
anim = unreal.load_asset("/Game/Characters/RifleMale/rifle_male_idle")
comp.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
comp.set_editor_property(
    "animation_data",
    unreal.SingleAnimationPlayData(anim_to_play=anim, saved_looping=True, saved_playing=True),
)
"ok"
