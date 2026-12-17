(animgraph `AnimGraph`
  (bind Loco (`StateMachine` :`Machine` `Locomotion`))
  (bind Output (`Root` :`Result` Loco)))
(statemachine `Locomotion`
  (entry `Idle`)
  (state `Idle`
    (bind IdleClip (`SequencePlayer` :`Sequence` "/Game/Characters/RifleMale/rifle_male_idle_v2_Anim.rifle_male_idle_v2_Anim"))
    (bind Out (`StateResult` :`Result` IdleClip)))
  (state `Run`
    (bind RunClip (`SequencePlayer` :`Sequence` "/Game/Characters/RifleMale/rifle_male_run_v2_Anim.rifle_male_run_v2_Anim"))
    (bind Out (`StateResult` :`Result` RunClip)))
  (state `AimIdle`
    (bind AimClip (`SequencePlayer` :`Sequence` "/Game/Characters/RifleMale/rifle_male_aim_v2_Anim.rifle_male_aim_v2_Anim"))
    (bind Out (`StateResult` :`Result` AimClip)))
  (state `AimRun`
    (bind AimRunClip (`SequencePlayer` :`Sequence` "/Game/Characters/RifleMale/rifle_male_aim_run_v2_Anim.rifle_male_aim_run_v2_Anim"))
    (bind Out (`StateResult` :`Result` AimRunClip)))
  (transition `Idle` `Run` :`CrossfadeDuration` 0.15 (rule (> (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)) 5.0)))
  (transition `Run` `Idle` :`CrossfadeDuration` 0.15 (rule (< (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)) 5.0)))
  (transition `Idle` `AimIdle` :`CrossfadeDuration` 0.10 (rule (`self.bIsAiming`)))
  (transition `Run` `AimRun` :`CrossfadeDuration` 0.10 (rule (`self.bIsAiming`)))
  (transition `AimIdle` `AimRun` :`CrossfadeDuration` 0.15 (rule (> (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)) 5.0)))
  (transition `AimRun` `AimIdle` :`CrossfadeDuration` 0.15 (rule (< (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)) 5.0)))
  (transition `AimIdle` `Idle` :`CrossfadeDuration` 0.15 (rule (`KismetMathLibrary.Not_PreBool` (`self.bIsAiming`))))
  (transition `AimRun` `Run` :`CrossfadeDuration` 0.15 (rule (`KismetMathLibrary.Not_PreBool` (`self.bIsAiming`)))))
