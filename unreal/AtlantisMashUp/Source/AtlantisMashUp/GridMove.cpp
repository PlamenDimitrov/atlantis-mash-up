#include "GridMove.h"

#include "MobSpells.h"

#include "Components/SceneComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "LatentActions.h"

namespace
{
	/** How far past its target time a step ran, kept for the step started in the same frame. */
	struct FRest { float Seconds; uint64 Frame; };
	TMap<TWeakObjectPtr<USceneComponent>, FRest> Rests;

	class FStepAction : public FPendingLatentAction
	{
	public:
		TWeakObjectPtr<USceneComponent> Component;
		FVector From, To;
		FQuat FromTurn, ToTurn;
		float Duration = 0, Elapsed = 0;
		uint64 StartFrame = 0;
		FLatentActionInfo Info;

		void Place() const
		{
			const float Part = Duration > 0 ? FMath::Clamp(Elapsed / Duration, 0.f, 1.f) : 1.f;
			Component->SetWorldLocationAndRotation(FMath::Lerp(From, To, Part), FQuat::Slerp(FromTurn, ToTurn, Part));
		}

		virtual void UpdateOperation(FLatentResponse& Response) override
		{
			if (!Component.IsValid())
			{
				Response.DoneIf(true);
				return;
			}
			if (GFrameCounter != StartFrame)    // the frame it started in is already counted in the rest it was given
			{
				// stunned or held, the player's hero stands still in the middle of its step and goes on afterwards
				const APawn* Pawn = Cast<APawn>(Component->GetOwner());
				if (!(Pawn && Pawn->IsLocallyControlled() && Pawn->IsPlayerControlled() && MobSpells::Held())) { Elapsed += Response.ElapsedTime(); }
			}
			Place();
			if (Elapsed >= Duration)
			{
				Rests.Add(Component, { Elapsed - Duration, GFrameCounter });
			}
			Response.FinishAndTriggerIf(Elapsed >= Duration, Info.ExecutionFunction, Info.Linkage, Info.CallbackTarget);
		}
	};
}

void UGridMoveLibrary::StepTo(const UObject* Context, USceneComponent* Component, FVector Target, FRotator Rotation, float Duration, FLatentActionInfo Info)
{
	UWorld* World = GEngine->GetWorldFromContextObject(Context, EGetWorldErrorMode::LogAndReturnNull);
	if (!World || !Component || !Info.CallbackTarget)
	{
		return;
	}
	FLatentActionManager& Manager = World->GetLatentActionManager();
	if (Manager.FindExistingAction<FStepAction>(Info.CallbackTarget, Info.UUID))
	{
		return;                              // a step is under way; the Blueprint orders one at a time
	}
	FStepAction* Step = new FStepAction;
	Step->Component = Component;
	Step->From = Component->GetComponentLocation();
	Step->To = Target;
	Step->FromTurn = Component->GetComponentQuat();
	Step->ToTurn = Rotation.Quaternion();
	Step->Duration = Duration;
	Step->StartFrame = GFrameCounter;
	Step->Info = Info;
	if (const FRest* Rest = Rests.Find(Component); Rest && Rest->Frame == GFrameCounter)
	{
		Step->Elapsed = FMath::Min(Rest->Seconds, Duration);
		Step->Place();
	}
	Rests.Remove(Component);
	Manager.AddNewAction(Info.CallbackTarget, Info.UUID, Step);
}
