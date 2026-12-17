(event `self.ReceiveTick`
  (if (> (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)) 5.0)
    (if (not (`self.bIsRunning`))
      (set `self.bIsRunning` true)
      (`SkeletalMeshComponent.PlayAnimation` :`self` (`self.Mesh`) :`NewAnimToPlay` (`self.RunAnim`) :`bLooping` true))
    (if (`self.bIsRunning`)
      (set `self.bIsRunning` false)
      (`SkeletalMeshComponent.PlayAnimation` :`self` (`self.Mesh`) :`NewAnimToPlay` (`self.IdleAnim`) :`bLooping` true))))
