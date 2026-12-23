#include "HeroPreview.h"

#include "HeroGear.h"

#include "Engine/SkeletalMesh.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/PointLight.h"
#include "Engine/SceneCapture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "TimerManager.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"
#include "HAL/IConsoleManager.h"

namespace
{
	// Tuning without a rebuild: type "ap.PreviewEV 6.5" or "ap.PreviewLight 0.5" in the console while the window is open, then turn the hero.
	// EV is the fixed exposure of the picture (higher = darker), Light multiplies the three lights.
	TAutoConsoleVariable<float> CVarPreviewEV(TEXT("ap.PreviewEV"), 6.f, TEXT("Exposure of the inventory hero picture (EV100, fixed)."));
	TAutoConsoleVariable<float> CVarPreviewLight(TEXT("ap.PreviewLight"), 1.f, TEXT("Brightness of the inventory hero picture lights (multiplier)."));
	const FLightingChannels OwnChannel = [] { FLightingChannels Channels; Channels.bChannel0 = false; Channels.bChannel1 = true; return Channels; }();

	// Far below every level, so the copy is never seen by the player's camera.
	const FVector Home(0.0, 0.0, -30000.0);
	constexpr float CameraFov = 30.f;                    // degrees, across the picture

	/** Centimetres from the soles to the top of the head, or of the helm when one is worn: read from the worn models, so any hero fits. */
	float Tallness(const ACharacter& Hero)
	{
		float Tall = 0.f;
		TArray<USkeletalMeshComponent*> Meshes;
		Hero.GetComponents(Meshes);
		for (const USkeletalMeshComponent* Mesh : Meshes)
		{
			const USkeletalMesh* Model = Mesh->GetSkeletalMeshAsset();
			if (!Model || !Mesh->IsVisible()) { continue; }
			const FString Name = Model->GetName();
			if (Name.Contains(TEXT("_Head")) || Name.Contains(TEXT("_Helm")))
			{
				Tall = FMath::Max(Tall, static_cast<float>(Model->GetImportedBounds().GetBox().Max.Z * Mesh->GetComponentScale().Z));
			}
		}
		return Tall > 50.f ? Tall : 180.f;
	}
}

FHeroPreview::~FHeroPreview()
{
	Close();
}

void FHeroPreview::Open(UWorld& InWorld, const APawn& Own, uint8 HeroClass, uint32 Gear, uint8 Rare)
{
	if (IsOpen())
	{
		Dress(HeroClass, Gear, Rare);
		return;
	}
	World = &InWorld;
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	const FTransform HeroAt(FRotator::ZeroRotator, Home);
	ACharacter* Hero = InWorld.SpawnActor<ACharacter>(Own.GetClass(), HeroAt, Params);
	if (!Hero)
	{
		return;
	}
	Pawn = Hero;
	Hero->GetCharacterMovement()->DisableMovement();
	Hero->SetActorEnableCollision(false);
	Hero->SetActorTickEnabled(true);
	if (USkeletalMeshComponent* Body = Hero->GetMesh())
	{
		Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	}
	const TCHAR* Classes[] = { TEXT("SetHeroRifle"), TEXT("SetHeroMage"), TEXT("SetHeroWarrior"), TEXT("SetHeroMedic") };
	if (HeroClass < UE_ARRAY_COUNT(Classes))
	{
		if (UFunction* Event = Hero->FindFunction(FName(Classes[HeroClass])))
		{
			if (Event->NumParms == 0) { Hero->ProcessEvent(Event, nullptr); }
		}
	}

	Target.Reset(NewObject<UTextureRenderTarget2D>());
	Target->RenderTargetFormat = RTF_RGBA8_SRGB;
	Target->ClearColor = FLinearColor(0.1f, 0.14f, 0.18f, 1.f);
	Target->InitAutoFormat(Width * 2, Height * 2); // drawn at twice the size it is shown at, so the picture is smooth
	Target->UpdateResourceImmediate(true);
	Image = FSlateBrush();
	Image.SetResourceObject(Target.Get());
	Image.ImageSize = FVector2f(Width, Height);

	const FTransform CameraAt(FRotator::ZeroRotator, Home);
	ASceneCapture2D* Shot = InWorld.SpawnActor<ASceneCapture2D>(ASceneCapture2D::StaticClass(), CameraAt, Params);
	Camera = Shot;
	if (Shot)
	{
		USceneCaptureComponent2D* Capture = Shot->GetCaptureComponent2D();
		Capture->TextureTarget = Target.Get();
		Capture->CaptureSource = SCS_FinalColorLDR;
		Capture->bCaptureEveryFrame = false;
		Capture->bCaptureOnMovement = false;
		Capture->bAlwaysPersistRenderingState = true;
		Capture->FOVAngle = CameraFov;
		Capture->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
		Capture->ShowOnlyActors.Add(Hero);
		Capture->ShowFlags.SetAtmosphere(false);
		Capture->ShowFlags.SetFog(false);
		Capture->ShowFlags.SetBloom(false);
		Capture->ShowFlags.SetMotionBlur(false);
	}

	// A plain bluish wall behind the hero (lit by the same lights), so the hero is seen against a calm background and not black.
	if (UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")))
	{
		const FTransform WallAt(FRotator(-90.f, 0.f, 0.f), Home + FVector(-330.0, 0.0, 60.0), FVector(14.f, 14.f, 1.f));
		if (AStaticMeshActor* Wall = InWorld.SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), WallAt, Params))
		{
			UStaticMeshComponent* Mesh = Wall->GetStaticMeshComponent();
			Mesh->SetMobility(EComponentMobility::Movable);
			Mesh->SetStaticMesh(Plane);
			Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Mesh->SetCastShadow(false);
			Mesh->SetLightingChannels(false, true, false);
			if (UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")))
			{
				UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(Base, Wall);
				Paint->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.22f, 0.3f, 0.4f));
				Mesh->SetMaterial(0, Paint);
			}
			Backdrop = Wall;
		}
	}

	// A soft key light from the front left, a dim fill from the right and a teal rim from behind; only near the copy.
	struct FLight { FVector At; FLinearColor Colour; float Lumens; };
	const FLight Setup[] = {
		{ FVector(220.0, -170.0, 150.0), FLinearColor(1.f, 0.95f, 0.85f), 9000.f },
		{ FVector(200.0, 190.0, 40.0), FLinearColor(0.7f, 0.8f, 1.f), 2500.f },
		{ FVector(-190.0, 20.0, 170.0), FLinearColor(0.4f, 0.9f, 1.f), 6000.f },
		{ FVector(320.0, 0.0, 60.0), FLinearColor(1.f, 1.f, 1.f), 1500.f } };   // from the camera side, only lifts the dark side
	for (const FLight& Spec : Setup)
	{
		const FTransform LightAt(FRotator::ZeroRotator, Home + Spec.At);
		APointLight* Light = InWorld.SpawnActor<APointLight>(APointLight::StaticClass(), LightAt, Params);
		if (Light)
		{
			UPointLightComponent* Component = Light->PointLightComponent;
			Component->SetMobility(EComponentMobility::Movable);
			Component->SetIntensityUnits(ELightUnits::Lumens);
			Component->SetIntensity(Spec.Lumens);
			Component->SetLightColor(Spec.Colour);
			Component->SetAttenuationRadius(900.f);
			Component->SetSourceRadius(0.f);
			Component->SetCastShadows(false);
			Component->LightingChannels = OwnChannel;   // the sun and the sky of the level do not light the copy
			Component->MarkRenderStateDirty();
		}
		Lights.Add(Light);
	}

	Dress(HeroClass, Gear, Rare);
}

void FHeroPreview::Close()
{
	if (UWorld* Current = World.Get())
	{
		Current->GetTimerManager().ClearTimer(LaterTimer);
	}
	if (ACharacter* Hero = Pawn.Get()) { Hero->Destroy(); }
	if (ASceneCapture2D* Shot = Camera.Get()) { Shot->Destroy(); }
	if (AActor* Wall = Backdrop.Get()) { Wall->Destroy(); }
	Backdrop.Reset();
	for (const TWeakObjectPtr<APointLight>& Light : Lights)
	{
		if (APointLight* Actor = Light.Get()) { Actor->Destroy(); }
	}
	Lights.Reset();
	Pawn.Reset();
	Camera.Reset();
	Image = FSlateBrush();
	Target.Reset();
}

void FHeroPreview::Dress(uint8 HeroClass, uint32 Gear, uint8 Rare)
{
	ACharacter* Hero = Pawn.Get();
	if (!Hero)
	{
		return;
	}
	UHeroGear::Dress(*Hero, HeroClass, Gear, Rare);
	// The picture always shows the full model detail, whatever the quality preset asks for the world.
	TArray<USkeletalMeshComponent*> Meshes;
	Hero->GetComponents(Meshes);
	for (USkeletalMeshComponent* Mesh : Meshes)
	{
		Mesh->SetForcedLOD(1);
		Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	}
	TArray<UPrimitiveComponent*> Parts;
	Hero->GetComponents(Parts);
	for (UPrimitiveComponent* Part : Parts)
	{
		Part->SetLightingChannels(false, true, false);   // lit by the three lights of the picture only
	}
	if (USceneCaptureComponent2D* Capture = Camera.IsValid() ? Camera->GetCaptureComponent2D() : nullptr)
	{
		Capture->ShowOnlyActors.Reset();
		Capture->ShowOnlyActors.Add(Hero);
		if (AActor* Wall = Backdrop.Get()) { Capture->ShowOnlyActors.Add(Wall); }
	}
	Aim();
	DrawLater(0.25f);   // the new pieces and the pose need a moment before they can be drawn
}

void FHeroPreview::View(float NewTurn, float NewTilt, float NewZoom)
{
	Turn = FMath::Fmod(NewTurn, 360.f);
	Tilt = FMath::Clamp(NewTilt, -10.f, 60.f);
	Zoom = FMath::Clamp(NewZoom, 0.26f, 0.98f);   // the slider shows this range only
	Aim();
	Draw();
}

void FHeroPreview::Aim()
{
	ACharacter* Hero = Pawn.Get();
	ASceneCapture2D* Shot = Camera.Get();
	if (!Hero || !Shot)
	{
		return;
	}
	Hero->SetActorRotation(FRotator(0.f, Turn, 0.f));
	// The whole hero with a margin at the widest zoom, the head at the closest, for a hero of any height.
	const float Tall = Tallness(*Hero);
	const float Close = (Zoom - 0.26f) / 0.72f;
	const float Seen = 2.f * FMath::Tan(FMath::DegreesToRadians(CameraFov * 0.5f)) * Height / Width;   // picture height at 1 cm
	const float Distance = FMath::Lerp(Tall * 1.2f / Seen, Tall * 0.96f, Close);
	const double Floor = Hero->GetMesh() ? Hero->GetMesh()->GetRelativeLocation().Z : -95.0;
	const FVector Centre = Home + FVector(0.0, 0.0, Floor + Tall * FMath::Lerp(0.49f, 0.915f, Close));
	const float Up = FMath::DegreesToRadians(Tilt);
	const FVector At = Centre + FVector(FMath::Cos(Up), 0.0, FMath::Sin(Up)) * Distance;
	Shot->SetActorLocationAndRotation(At, FRotationMatrix::MakeFromX(Centre - At).Rotator());
}

void FHeroPreview::Draw()
{
	if (ASceneCapture2D* Shot = Camera.Get())
	{
		USceneCaptureComponent2D* Capture = Shot->GetCaptureComponent2D();
		const float EV = CVarPreviewEV.GetValueOnGameThread();
		FPostProcessSettings& Post = Capture->PostProcessSettings;
		Post.bOverride_AutoExposureMinBrightness = true;
		Post.bOverride_AutoExposureMaxBrightness = true;
		Post.AutoExposureMinBrightness = EV;
		Post.AutoExposureMaxBrightness = EV;
		Capture->PostProcessBlendWeight = 1.f;
		const float Scale = CVarPreviewLight.GetValueOnGameThread();
		const float Base[] = { 13000.f, 4000.f, 8000.f, 3000.f };
		for (int32 Index = 0; Index < Lights.Num() && Index < UE_ARRAY_COUNT(Base); ++Index)
		{
			if (APointLight* Light = Lights[Index].Get()) { Light->PointLightComponent->SetIntensity(Base[Index] * Scale); }
		}
		if (ACharacter* Hero = Pawn.Get())
		{
			if (USkeletalMeshComponent* Body = Hero->GetMesh()) { Body->RefreshBoneTransforms(); }
		}
		Capture->CaptureScene();
	}
}

void FHeroPreview::DrawLater(float Seconds)
{
	if (UWorld* Current = World.Get())
	{
		Current->GetTimerManager().SetTimer(LaterTimer, FTimerDelegate::CreateRaw(this, &FHeroPreview::Draw), Seconds, false);
	}
}
