#include "Mobs.h"
#include "Amount.h"
#include "DamageArt.h"
#include "ShotFx.h"

#include "OtherHeroes.h"

#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"

namespace
{
	/** Scale: the size in the game, small enough that a camp does not hide the fight. Tall: the model itself in cm. Strike: how its hit looks. bOwnClips: the clips lie beside the model (the water monsters). */
	struct FBreed { const TCHAR* Pascal; const TCHAR* Name; bool bBeast; double Scale; float Tall; ShotFx::EStrike Strike; bool bOwnClips = false; };
	// By server mob id, from 1 (the mob table of the server); 15 is the Medic's archer.
	const FBreed Breeds[] = {
		{ TEXT("RockTroll"), TEXT("Rock Troll"), false, 0.85, 201.f, ShotFx::EStrike::RockPound },
		{ TEXT("StoneGolem"), TEXT("Stone Golem"), false, 0.79, 227.f, ShotFx::EStrike::Boulder },
		{ TEXT("MountainOgre"), TEXT("Mountain Ogre"), false, 0.83, 218.f, ShotFx::EStrike::ClubPound },
		{ TEXT("Cyclops"), TEXT("Cyclops"), false, 0.74, 270.f, ShotFx::EStrike::LavaBoulder },
		{ TEXT("Chimera"), TEXT("Chimera"), true, 1.0, 129.f, ShotFx::EStrike::FireBreath },
		{ TEXT("NemeanHound"), TEXT("Nemean Hound"), true, 0.75, 133.f, ShotFx::EStrike::FireBite },
		{ TEXT("Minotaur"), TEXT("Minotaur"), false, 0.79, 241.f, ShotFx::EStrike::Axe },
		{ TEXT("BullFighter"), TEXT("Bull Fighter"), false, 0.8, 212.f, ShotFx::EStrike::Sword },
		{ TEXT("LabyrinthGuard"), TEXT("Labyrinth Guard"), false, 0.83, 192.f, ShotFx::EStrike::Spear },
		{ TEXT("Dryad"), TEXT("Dryad"), false, 0.82, 183.f, ShotFx::EStrike::Leaves },
		{ TEXT("Faun"), TEXT("Faun"), false, 0.75, 201.f, ShotFx::EStrike::Dagger },
		{ TEXT("Treant"), TEXT("Treant"), false, 0.63, 301.f, ShotFx::EStrike::RootPound },
		{ TEXT("Cetus"), TEXT("Cetus (Boss)"), true, 2.86, 154.f, ShotFx::EStrike::WaterJet },
		{ TEXT("ElderChimera"), TEXT("Elder Chimera (Elite)"), true, 1.86, 129.f, ShotFx::EStrike::Claws },
		{ TEXT("SkeletonArcher"), TEXT("Skeleton Archer"), false, 0.9, 184.f, ShotFx::EStrike::None },
		{ TEXT("ReefPiranha"), TEXT("Reef Piranha"), false, 0.85, 131.f, ShotFx::EStrike::Bite, true },
		{ TEXT("SpikebackPuffer"), TEXT("Spikeback Puffer"), false, 0.85, 130.f, ShotFx::EStrike::Spines, true },
		{ TEXT("RazorBarracuda"), TEXT("Razor Barracuda"), false, 0.8, 111.f, ShotFx::EStrike::Bite, true },
		{ TEXT("LancerSwordfish"), TEXT("Lancer Swordfish"), false, 0.75, 134.f, ShotFx::EStrike::Sword, true },
		{ TEXT("VenomLionfish"), TEXT("Venom Lionfish"), false, 0.9, 136.f, ShotFx::EStrike::Spines, true },
		{ TEXT("ThornbackRay"), TEXT("Thornback Ray"), false, 0.85, 93.f, ShotFx::EStrike::Spines, true },
		{ TEXT("TrenchMoray"), TEXT("Trench Moray"), false, 0.8, 154.f, ShotFx::EStrike::Bite, true },
		{ TEXT("IronshellCrab"), TEXT("Ironshell Crab"), false, 0.95, 87.f, ShotFx::EStrike::Axe, true },
		{ TEXT("HammerheadCrusher"), TEXT("Hammerhead Crusher"), false, 0.8, 141.f, ShotFx::EStrike::ClubPound, true },
		{ TEXT("StormEel"), TEXT("Storm Eel"), false, 0.8, 137.f, ShotFx::EStrike::Shock, true },
		{ TEXT("AbyssAngler"), TEXT("Abyss Angler"), false, 0.95, 131.f, ShotFx::EStrike::Shock, true },
		{ TEXT("MagmaGulper"), TEXT("Magma Gulper"), false, 0.95, 132.f, ShotFx::EStrike::FireBite, true },
		{ TEXT("OldIronjaw"), TEXT("Old Ironjaw (Elite)"), false, 1.0, 225.f, ShotFx::EStrike::Bite, true },
		{ TEXT("Kraken"), TEXT("Kraken (Boss)"), false, 1.0, 403.f, ShotFx::EStrike::WaterJet, true },
		// The Under-Labyrinth, server ids 30 to 47
		{ TEXT("CrystalSatyr"), TEXT("Crystal Satyr"), false, 1.0, 180.f, ShotFx::EStrike::Shock },
		{ TEXT("LabyrinthScarab"), TEXT("Labyrinth Scarab"), false, 1.0, 131.f, ShotFx::EStrike::Claws, true },
		{ TEXT("DrownedOarsman"), TEXT("Drowned Oarsman"), false, 1.0, 190.f, ShotFx::EStrike::ClubPound },
		{ TEXT("MinotaurSlave"), TEXT("Minotaur Slave"), false, 1.0, 230.f, ShotFx::EStrike::RockPound },
		{ TEXT("BronzeHoplite"), TEXT("Bronze Hoplite"), false, 1.0, 228.f, ShotFx::EStrike::Spear },
		{ TEXT("MazeSpectre"), TEXT("Maze Spectre"), false, 1.0, 222.f, ShotFx::EStrike::Claws },
		{ TEXT("ScarabMatriarch"), TEXT("Scarab Matriarch (Elite)"), false, 1.0, 219.f, ShotFx::EStrike::Spines, true },
		{ TEXT("CryptCaptain"), TEXT("Crypt Captain (Elite)"), false, 1.0, 230.f, ShotFx::EStrike::Sword },
		{ TEXT("LanternFerryman"), TEXT("Lantern Ferryman (Elite)"), false, 1.0, 250.f, ShotFx::EStrike::ClubPound },
		{ TEXT("Chainbreaker"), TEXT("Chainbreaker (Elite)"), false, 1.0, 270.f, ShotFx::EStrike::RockPound },
		{ TEXT("ClockworkCenturion"), TEXT("Clockwork Centurion (Elite)"), false, 1.0, 250.f, ShotFx::EStrike::Sword },
		{ TEXT("FurnaceCyclops"), TEXT("Furnace Cyclops (Elite)"), false, 1.0, 280.f, ShotFx::EStrike::LavaBoulder },
		{ TEXT("GearHound"), TEXT("Gear Hound (Elite)"), true, 1.0, 138.f, ShotFx::EStrike::FireBite },
		{ TEXT("OracleOfHades"), TEXT("Oracle of Hades (Elite)"), false, 1.0, 240.f, ShotFx::EStrike::Shock },
		{ TEXT("Cerberon"), TEXT("Cerberon (Boss)"), false, 1.0, 231.f, ShotFx::EStrike::FireBreath, true },
		{ TEXT("GearGorgon"), TEXT("The Gear Gorgon (Boss)"), false, 1.0, 300.f, ShotFx::EStrike::Spines, true },
		{ TEXT("LabyrinthOverseer"), TEXT("Labyrinth Overseer (Boss)"), false, 1.0, 320.f, ShotFx::EStrike::Axe },
		{ TEXT("Talos"), TEXT("Talos, the Bronze Giant (Boss)"), false, 1.0, 420.f, ShotFx::EStrike::RockPound },
		// Meridian, server ids 48 to 65
		{ TEXT("WindUpSoldier"), TEXT("Wind-Up Soldier"), false, 1.0, 213.f, ShotFx::EStrike::Spear },
		{ TEXT("GearRat"), TEXT("Gear Rat"), false, 1.0, 170.f, ShotFx::EStrike::Claws },
		{ TEXT("Lamplighter"), TEXT("Lamplighter"), false, 1.0, 230.f, ShotFx::EStrike::FireBite },
		{ TEXT("PorcelainDancer"), TEXT("Porcelain Dancer"), false, 1.0, 199.f, ShotFx::EStrike::Sword },
		{ TEXT("ChimneyStalker"), TEXT("Chimney Stalker"), false, 1.0, 193.f, ShotFx::EStrike::Claws },
		{ TEXT("BrassConstable"), TEXT("Brass Constable"), false, 1.0, 220.f, ShotFx::EStrike::ClubPound },
		{ TEXT("ToyGeneral"), TEXT("Toy General (Elite)"), false, 1.0, 293.f, ShotFx::EStrike::Sword },
		{ TEXT("ClockSpider"), TEXT("Clock Spider (Elite)"), false, 1.0, 200.f, ShotFx::EStrike::Claws, true },
		{ TEXT("OrganPlayer"), TEXT("The Organ Player (Elite)"), false, 1.0, 283.f, ShotFx::EStrike::Shock },
		{ TEXT("IronCoachman"), TEXT("Iron Coachman (Elite)"), false, 1.0, 255.f, ShotFx::EStrike::Sword },
		{ TEXT("GlassAlchemist"), TEXT("Glass Alchemist (Elite)"), false, 1.0, 230.f, ShotFx::EStrike::Shock },
		{ TEXT("PendulumExecutioner"), TEXT("Pendulum Executioner (Elite)"), false, 1.0, 260.f, ShotFx::EStrike::Axe },
		{ TEXT("TwinDuellist"), TEXT("Twin Duellist (Elite)"), false, 1.0, 221.f, ShotFx::EStrike::Sword },
		{ TEXT("TowerGuard"), TEXT("Tower Guard (Elite)"), false, 1.0, 368.f, ShotFx::EStrike::Spear },
		{ TEXT("PuppetMistress"), TEXT("The Puppet Mistress (Boss)"), false, 1.0, 395.f, ShotFx::EStrike::Claws },
		{ TEXT("MidnightBell"), TEXT("The Midnight Bell (Boss)"), false, 1.0, 450.f, ShotFx::EStrike::RockPound, true },
		{ TEXT("OtherHero"), TEXT("The Other Hero (Boss)"), false, 1.0, 300.f, ShotFx::EStrike::Sword },
		{ TEXT("TheClockmaker"), TEXT("The Clockmaker (Boss)"), false, 1.0, 507.f, ShotFx::EStrike::Axe },
		// Port Mercy, server ids 66 to 83
		{ TEXT("HarborDeckhand"), TEXT("Harbor Deckhand"), false, 1.0, 190.f, ShotFx::EStrike::Spear, true },
		{ TEXT("BilgeBrute"), TEXT("Bilge Brute"), false, 1.0, 220.f, ShotFx::EStrike::ClubPound },
		{ TEXT("BarnacleDiver"), TEXT("Barnacle Diver"), false, 1.0, 200.f, ShotFx::EStrike::Spear },
		{ TEXT("PowderMonkey"), TEXT("Powder Monkey"), false, 1.0, 148.f, ShotFx::EStrike::FireBite },
		{ TEXT("AetherMusketeer"), TEXT("Aether Musketeer"), false, 1.0, 194.f, ShotFx::EStrike::Shock, true },
		{ TEXT("IroncladBosun"), TEXT("Ironclad Bosun"), false, 1.0, 225.f, ShotFx::EStrike::Axe },
		{ TEXT("HarpoonerQueen"), TEXT("Harpooner Queen (Elite)"), false, 1.0, 245.f, ShotFx::EStrike::Spear, true },
		{ TEXT("CannonCarrier"), TEXT("Cannon Carrier (Elite)"), false, 1.0, 282.f, ShotFx::EStrike::Boulder, true },
		{ TEXT("DrownedSurgeon"), TEXT("Drowned Surgeon (Elite)"), false, 1.0, 245.f, ShotFx::EStrike::Sword },
		{ TEXT("CoralHulk"), TEXT("Coral Hulk (Elite)"), false, 1.0, 304.f, ShotFx::EStrike::RockPound },
		{ TEXT("SirenOfTheWreck"), TEXT("Siren of the Wreck (Elite)"), false, 1.0, 249.f, ShotFx::EStrike::Shock },
		{ TEXT("AnchorKnight"), TEXT("Anchor Knight (Elite)"), false, 1.0, 260.f, ShotFx::EStrike::Axe },
		{ TEXT("QuartermasterHook"), TEXT("Quartermaster Hook (Elite)"), false, 1.0, 245.f, ShotFx::EStrike::Sword },
		{ TEXT("FirstMateVance"), TEXT("First Mate Vance (Elite)"), false, 1.0, 256.f, ShotFx::EStrike::Sword },
		{ TEXT("CustomsJudge"), TEXT("The Customs Judge (Boss)"), false, 1.0, 332.f, ShotFx::EStrike::ClubPound },
		{ TEXT("OldBarnacle"), TEXT("Old Barnacle (Boss)"), false, 1.0, 400.f, ShotFx::EStrike::Claws, true },
		{ TEXT("TheFigurehead"), TEXT("The Figurehead (Boss)"), false, 1.0, 405.f, ShotFx::EStrike::Spear },
		{ TEXT("CaptainDreadtide"), TEXT("Captain Dreadtide (Boss)"), false, 1.0, 422.f, ShotFx::EStrike::Axe },
		// Cinder Forum, server ids 84 to 101
		{ TEXT("CinderImp"), TEXT("Cinder Imp"), false, 1.0, 140.f, ShotFx::EStrike::RockPound },
		{ TEXT("AshLegionary"), TEXT("Ash Legionary"), false, 1.0, 206.f, ShotFx::EStrike::Sword },
		{ TEXT("EmberHound"), TEXT("Ember Hound"), true, 1.0, 105.f, ShotFx::EStrike::FireBite },
		{ TEXT("LavaSlinger"), TEXT("Lava Slinger"), false, 1.0, 180.f, ShotFx::EStrike::LavaBoulder },
		{ TEXT("ArenaNetter"), TEXT("Arena Netter"), false, 1.0, 221.f, ShotFx::EStrike::Spear },
		{ TEXT("HellfireCrusader"), TEXT("Hellfire Crusader"), false, 1.0, 219.f, ShotFx::EStrike::Sword },
		{ TEXT("PitChampion"), TEXT("Pit Champion (Elite)"), false, 1.0, 269.f, ShotFx::EStrike::Sword },
		{ TEXT("AshCenturion"), TEXT("Ash Centurion (Elite)"), false, 1.0, 258.f, ShotFx::EStrike::ClubPound },
		{ TEXT("MagmaBull"), TEXT("Magma Bull (Elite)"), true, 1.0, 187.f, ShotFx::EStrike::RockPound },
		{ TEXT("VestalOfEmbers"), TEXT("Vestal of Embers (Elite)"), false, 1.0, 230.f, ShotFx::EStrike::Shock },
		{ TEXT("ChariotBreaker"), TEXT("Chariot Breaker (Elite)"), false, 1.0, 280.f, ShotFx::EStrike::ClubPound },
		{ TEXT("ForgeGolem"), TEXT("Forge Golem (Elite)"), false, 1.0, 273.f, ShotFx::EStrike::RockPound },
		{ TEXT("AshLion"), TEXT("Ash Lion (Elite)"), true, 1.0, 181.f, ShotFx::EStrike::Claws },
		{ TEXT("PraetorianOfCinders"), TEXT("Praetorian of Cinders (Elite)"), false, 1.0, 309.f, ShotFx::EStrike::Spear },
		{ TEXT("Beastmaster"), TEXT("The Beastmaster (Boss)"), false, 1.0, 300.f, ShotFx::EStrike::Claws },
		{ TEXT("SalamanderQueen"), TEXT("Salamander Queen (Boss)"), false, 1.0, 147.f, ShotFx::EStrike::FireBreath, true },
		{ TEXT("ForgeMasterIgnis"), TEXT("Forge Master Ignis (Boss)"), false, 1.0, 346.f, ShotFx::EStrike::RockPound },
		{ TEXT("GladiatorOfAsh"), TEXT("Gladiator of Ash (Boss)"), false, 1.0, 432.f, ShotFx::EStrike::Sword },
		// Ravnsfjord, server ids 102 to 119
		{ TEXT("IceWolf"), TEXT("Ice Wolf"), true, 1.0, 110.f, ShotFx::EStrike::Bite },
		{ TEXT("FjordReaver"), TEXT("Fjord Reaver"), false, 1.0, 207.f, ShotFx::EStrike::Axe },
		{ TEXT("FrozenOarsman"), TEXT("Frozen Oarsman"), false, 1.0, 200.f, ShotFx::EStrike::ClubPound },
		{ TEXT("RavenShaman"), TEXT("Raven Shaman"), false, 1.0, 218.f, ShotFx::EStrike::Shock },
		{ TEXT("ShieldMaiden"), TEXT("Shield Maiden"), false, 1.0, 208.f, ShotFx::EStrike::Spear },
		{ TEXT("FrostTroll"), TEXT("Frost Troll"), false, 1.0, 239.f, ShotFx::EStrike::ClubPound },
		{ TEXT("AlphaDirewolf"), TEXT("Alpha Direwolf (Elite)"), true, 1.0, 152.f, ShotFx::EStrike::Bite },
		{ TEXT("BerserkerBjorn"), TEXT("Berserker Bjorn (Elite)"), false, 1.0, 266.f, ShotFx::EStrike::Axe },
		{ TEXT("RuneCarver"), TEXT("Rune Carver (Elite)"), false, 1.0, 237.f, ShotFx::EStrike::ClubPound },
		{ TEXT("DraugrCaptain"), TEXT("Draugr Captain (Elite)"), false, 1.0, 274.f, ShotFx::EStrike::Sword },
		{ TEXT("RavenMother"), TEXT("Raven Mother (Elite)"), false, 1.0, 265.f, ShotFx::EStrike::Spines },
		{ TEXT("IceBear"), TEXT("Ice Bear (Elite)"), true, 1.0, 205.f, ShotFx::EStrike::Claws },
		{ TEXT("MammothRider"), TEXT("Mammoth Rider (Elite)"), true, 1.0, 329.f, ShotFx::EStrike::Spear },
		{ TEXT("HearthGuard"), TEXT("Hearth Guard (Elite)"), false, 1.0, 259.f, ShotFx::EStrike::Axe },
		{ TEXT("HelsFerrywoman"), TEXT("Hel's Ferrywoman (Boss)"), false, 1.0, 366.f, ShotFx::EStrike::Shock },
		{ TEXT("FrostGiant"), TEXT("The Frost Giant (Boss)"), false, 1.0, 400.f, ShotFx::EStrike::RockPound },
		{ TEXT("JarlRagnar"), TEXT("Jarl Ragnar (Boss)"), false, 1.0, 340.f, ShotFx::EStrike::Sword },
		{ TEXT("FrostSerpent"), TEXT("Frost Serpent (Boss)"), false, 1.0, 526.f, ShotFx::EStrike::Bite, true },
		// Hinokawa, server ids 120 to 137
		{ TEXT("AshigaruGunner"), TEXT("Ashigaru Gunner"), false, 1.0, 208.f, ShotFx::EStrike::Boulder, true },
		{ TEXT("LanternGhost"), TEXT("Lantern Ghost"), false, 1.0, 199.f, ShotFx::EStrike::FireBite, true },
		{ TEXT("Ronin"), TEXT("Ronin"), false, 1.0, 190.f, ShotFx::EStrike::Sword },
		{ TEXT("KitsuneInquisitor"), TEXT("Kitsune Inquisitor"), false, 1.0, 203.f, ShotFx::EStrike::Shock },
		{ TEXT("Kappa"), TEXT("Kappa"), false, 1.0, 174.f, ShotFx::EStrike::Spear },
		{ TEXT("SteamOni"), TEXT("Steam Oni"), false, 1.0, 241.f, ShotFx::EStrike::ClubPound },
		{ TEXT("MatchlockCaptain"), TEXT("Matchlock Captain (Elite)"), false, 1.0, 270.f, ShotFx::EStrike::Boulder, true },
		{ TEXT("TenguSwordmaster"), TEXT("Tengu Swordmaster (Elite)"), false, 1.0, 240.f, ShotFx::EStrike::Sword },
		{ TEXT("SpiderBride"), TEXT("Spider Bride (Elite)"), false, 1.0, 274.f, ShotFx::EStrike::Claws, true },
		{ TEXT("BellMonk"), TEXT("Bell Monk (Elite)"), false, 1.0, 270.f, ShotFx::EStrike::ClubPound },
		{ TEXT("NineTailFox"), TEXT("Nine-Tail Fox (Elite)"), true, 1.0, 295.f, ShotFx::EStrike::FireBite },
		{ TEXT("BambooShinobi"), TEXT("Bamboo Shinobi (Elite)"), false, 1.0, 220.f, ShotFx::EStrike::Axe },
		{ TEXT("ClockworkSamurai"), TEXT("Clockwork Samurai (Elite)"), false, 1.0, 280.f, ShotFx::EStrike::Spear },
		{ TEXT("ThunderDrummer"), TEXT("Thunder Drummer (Elite)"), false, 1.0, 260.f, ShotFx::EStrike::Shock },
		{ TEXT("BoneGiant"), TEXT("The Bone Giant (Boss)"), false, 1.0, 495.f, ShotFx::EStrike::Sword },
		{ TEXT("RiverDragon"), TEXT("River Dragon (Boss)"), false, 1.0, 339.f, ShotFx::EStrike::WaterJet, true },
		{ TEXT("LadyOfTheRedMoon"), TEXT("Lady of the Red Moon (Boss)"), false, 1.0, 335.f, ShotFx::EStrike::Shock },
		{ TEXT("DemonShogun"), TEXT("The Demon Shogun (Boss)"), false, 1.0, 442.f, ShotFx::EStrike::Axe },
	};
	/** Seconds from the server's hit to the moment the attack clip strikes (its middle, at the speed it is played). */
	constexpr float StrikeAfter = 0.41f;
	constexpr double ForgetAfter = 3.5;     // the server mentions every monster in view at least once a second
	// cm per second: the server's MOB_TILES_PER_SECOND. Any faster and a monster stops at every tile to wait.
	constexpr double WalkSpeed = 350.0;
	constexpr double BehindSpeed = 1.5 * WalkSpeed; // when more than two tiles are waiting
	// A walk starts this late, so a tile reported up to this much later than usual does not stop it.
	constexpr double StartDelay = 0.12;
	constexpr double TeleportBeyond = 700.0;
	constexpr double CapsuleHalf = 90.0, CapsuleRadius = 60.0;

	enum class EAnim : uint8 { None, Idle, Walk, Attack, Death };

	struct FMob
	{
		TWeakObjectPtr<AActor> Actor;
		TWeakObjectPtr<USkeletalMeshComponent> Mesh;
		uint8 Type = 0;
		FIntPoint Tile = FIntPoint::ZeroValue;
		TArray<FIntPoint> Way;             // tiles the server named and the actor has still to pass, in order
		uint8 Percent = 100;
		uint8 ShownPercent = 100;          // the health bar: behind Percent while a shot is still in the air
		double LandsAt = 0;                // when that shot arrives
		bool bDead = false;
		double Heard = 0, AttackUntil = 0;
		double StrikesAt = 0;              // when the attack clip of a spell starts, 0: no spell
		double StartAt = 0, MovedAt = 0;   // when a new walk may begin, and when it last moved
		EAnim Anim = EAnim::None;
	};
	TMap<uint32, FMob> All;

	struct FPop { FString Text; FVector Where; double Born; uint8 Kind; };
	TArray<FPop> Pops;

	UAnimSequence* Clip(const FBreed& Kind, const TCHAR* Humanoid, const TCHAR* Beast)
	{
		if (Kind.bOwnClips)       // AN_Beast_Walk -> AN_<its name>_Walk
		{
			const FString Name = FString::Printf(TEXT("AN_%s%s"), Kind.Pascal, Beast + 8);
			return LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/Characters/Mobs/%s/%s.%s"), Kind.Pascal, *Name, *Name));
		}
		const FString Path = Kind.bBeast ? FString::Printf(TEXT("/Game/Characters/Mobs/Beasts/Anims/%s.%s"), Beast, Beast)
			: FString(Humanoid);
		return LoadObject<UAnimSequence>(nullptr, *Path);
	}

	void Play(FMob& Mob, EAnim Anim)
	{
		USkeletalMeshComponent* Mesh = Mob.Mesh.Get();
		if (!Mesh || Mob.Anim == Anim || Mob.Type < 1 || Mob.Type > UE_ARRAY_COUNT(Breeds))
		{
			return;
		}
		const FBreed& Kind = Breeds[Mob.Type - 1];
		UAnimSequence* Sequence = nullptr;
		bool bLoop = true;
		float Rate = 1.f;
		switch (Anim)
		{
		case EAnim::Idle: Sequence = Clip(Kind, TEXT("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle.MM_Idle"), TEXT("AN_Beast_Idle")); break;
		case EAnim::Walk:
			Sequence = Clip(Kind, TEXT("/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd.MF_Unarmed_Walk_Fwd"), TEXT("AN_Beast_Walk"));
			Rate = Kind.bOwnClips ? 1.f : FMath::Min((Kind.bBeast ? 1.2f : 1.7f) / float(Kind.Scale), 2.4f);      // short legs take quicker steps
			break;
		case EAnim::Attack: Sequence = Clip(Kind, TEXT("/Game/Characters/Mobs/Anims/AN_Mob_Attack.AN_Mob_Attack"), TEXT("AN_Beast_Attack")); bLoop = false; Rate = Kind.bOwnClips ? 1.f : Kind.bBeast ? 1.4f : 1.8f; break;
		case EAnim::Death: Sequence = Clip(Kind, TEXT("/Game/Characters/Mobs/Anims/AN_Mob_Death.AN_Mob_Death"), TEXT("AN_Beast_Death")); bLoop = false; break;
		default: break;
		}
		if (!Sequence)
		{
			return;
		}
		Mob.Anim = Anim;
		Mesh->PlayAnimation(Sequence, bLoop);
		Mesh->SetPlayRate(Rate);
	}

	FVector Ground(UWorld& World, FVector At, const AActor* Ignore)
	{
		FHitResult Hit;
		FCollisionQueryParams Params;
		Params.AddIgnoredActor(Ignore);
		if (World.LineTraceSingleByObjectType(Hit, At + FVector(0, 0, 4000), At - FVector(0, 0, 4000), FCollisionObjectQueryParams(ECC_WorldStatic), Params))
		{
			At.Z = Hit.ImpactPoint.Z;
		}
		return At;
	}

	AActor* Spawn(UWorld& World, const FBreed& Kind, FVector At)
	{
		USkeletalMesh* Model = LoadObject<USkeletalMesh>(nullptr,
			*FString::Printf(TEXT("/Game/Characters/Mobs/%s/SKM_%s.SKM_%s"), Kind.Pascal, Kind.Pascal, Kind.Pascal));
		if (!Model)
		{
			return nullptr;
		}
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		AActor* Actor = World.SpawnActor<AActor>(AActor::StaticClass(), FTransform(At), Params);
		if (!Actor)
		{
			return nullptr;
		}
		// A capsule is the root: the mesh has no physics asset, so the capsule is what a click hits (visibility only).
		UCapsuleComponent* Capsule = NewObject<UCapsuleComponent>(Actor, TEXT("Hit"));
		const float Wide = Kind.bOwnClips && Kind.Tall > 200.f ? 150.f : FMath::Clamp(CapsuleRadius / Kind.Scale, 40.0, CapsuleHalf);
		Capsule->InitCapsuleSize(Wide, FMath::Max<float>(Wide, CapsuleHalf));      // a small monster is as easy to tap
		Capsule->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		Capsule->SetCollisionResponseToAllChannels(ECR_Ignore);
		Capsule->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
		Capsule->SetCollisionObjectType(ECC_WorldDynamic);
		Actor->SetRootComponent(Capsule);
		Capsule->RegisterComponent();
		USkeletalMeshComponent* Mesh = NewObject<USkeletalMeshComponent>(Actor, TEXT("Body"));
		Mesh->SetSkeletalMesh(Model);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetupAttachment(Capsule);
		Mesh->SetRelativeLocation(FVector(0, 0, -CapsuleHalf));
		Mesh->SetRelativeRotation(FRotator(0, -90, 0));           // the models face +Y, the actor's front is +X
		Mesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Mesh->RegisterComponent();
		Actor->SetActorScale3D(FVector(Kind.Scale));
		return Actor;
	}

	FVector TileWorld(FIntPoint Tile)
	{
		return FVector(Tile.X * 100.0, Tile.Y * 100.0, 0);
	}
}

void Mobs::Seen(APawn& Own, uint32 Id, uint8 Type, FIntPoint Tile, FIntPoint Goal, uint8 Percent, uint8 State)
{
	if (Type < 1 || Type > UE_ARRAY_COUNT(Breeds))
	{
		return;
	}
	UWorld* World = Own.GetWorld();
	FMob& Mob = All.FindOrAdd(Id);
	Mob.Heard = FPlatformTime::Seconds();
	AActor* Actor = Mob.Actor.Get();
	if (!Actor || Actor->GetWorld() != World)
	{
		if (State == 2)
		{
			All.Remove(Id);          // died out of our sight: nothing to show
			return;
		}
		const FVector At = Ground(*World, TileWorld(Tile), nullptr) + FVector(0, 0, CapsuleHalf * Breeds[Type - 1].Scale);
		Actor = Spawn(*World, Breeds[Type - 1], At);
		if (!Actor)
		{
			All.Remove(Id);
			return;
		}
		if (IsFriend(Id))
		{
			CastChecked<UCapsuleComponent>(Actor->GetRootComponent())->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		}
		Mob.Actor = Actor;
		Mob.Mesh = Cast<USkeletalMeshComponent>(Actor->GetRootComponent()->GetChildComponent(0));
		Mob.Anim = EAnim::None;
	}
	Mob.Type = Type;
	if (Mob.bDead && State == 0)
	{
		// back again (a camp fills in a second): stand up where the server says, without sliding there from the corpse
		Mob.bDead = false;
		Mob.Anim = EAnim::None;
		Mob.AttackUntil = 0;
		Mob.LandsAt = 0;
		Actor->SetActorLocation(Ground(*World, TileWorld(Tile), Actor) + FVector(0, 0, CapsuleHalf * Actor->GetActorScale3D().Z));
		Mob.Tile = Tile;
		Mob.Way.Reset();
		Play(Mob, EAnim::Idle);
	}
	if (Mob.Anim == EAnim::None || Mob.Way.Num() > 6)
	{
		Mob.Way.Reset();                   // new, or far behind: go straight to the newest tile
	}
	if (Mob.Way.IsEmpty() ? Tile != Mob.Tile : Tile != Mob.Way.Last())
	{
		if (Mob.Way.IsEmpty())
		{
			Mob.StartAt = Mob.Heard + StartDelay;
		}
		Mob.Way.Add(Tile);
	}
	Mob.Tile = Tile;
	Mob.Percent = Percent;
	if (State == 2 && !Mob.bDead)
	{
		Mob.bDead = true;
		if (Mob.Heard >= Mob.LandsAt) { Play(Mob, EAnim::Death); }      // else when the shot arrives (Tick)
	}
}

void Mobs::Damage(APawn* Own, uint32 OwnId, uint32 Attacker, uint32 Target, uint32 Amount, uint8 Flags, uint8 Percent, uint8 Kind, float Delay)
{
	const double Now = FPlatformTime::Seconds();
	const FString Text = (Flags & 1) ? FString(TEXT("Miss")) : ::Amount(Amount);
	// monsters are never hit by pure damage; what the player's side takes is red, unless it is a kind of its own
	const uint8 Dealt = (Flags & 1) ? DamageArt::Miss : Kind == DamageArt::Pure || Kind > DamageArt::TrueStrike ? DamageArt::Normal : Kind;
	const uint8 Taken = (Flags & 1) ? DamageArt::Miss : Kind == DamageArt::Poison || Kind == DamageArt::Pure ? Kind : DamageArt::Taken;
	if (Flags & 16)
	{
		// a heal: green, over the hero that got it
		const FMob* Friend = IsFriend(Target) ? All.Find(Target) : nullptr;
		const AActor* Healed = Friend ? Friend->Actor.Get()
			: Target == OwnId ? static_cast<const AActor*>(Own) : static_cast<const AActor*>(OtherHeroes::Find(Target));
		if (Healed && Amount > 0)
		{
			Pops.Add({ TEXT("+") + Text, Healed->GetActorLocation() + FVector(0, 0, 200), Now, DamageArt::Heal });
		}
		return;
	}
	if (FMob* Hit = (Flags & 2) ? nullptr : All.Find(Target))
	{
		if (AActor* Actor = Hit->Actor.Get())
		{
			Pops.Add({ Text, Actor->GetActorLocation() + FVector(0, 0, 230.0 * Actor->GetActorScale3D().Z), Now + Delay, IsFriend(Target) ? Taken : Dealt });
			if (!(Flags & 1)) { Hit->LandsAt = Now + Delay; }      // a miss neither holds anything nor shakes it
		}
	}
	else if ((Flags & 2) && Target == OwnId && Own)
	{
		Pops.Add({ Text, Own->GetActorLocation() + FVector(0, 0, 200), Now + Delay, Taken });
	}
	else if (const AActor* Rival = (Flags & 2) && Attacker == OwnId ? static_cast<const AActor*>(OtherHeroes::Find(Target)) : nullptr)
	{
		// the player hits another hero: two numbers, a normal and a pure one, each its own message
		Pops.Add({ Text, Rival->GetActorLocation() + FVector(0, 0, 200), Now + Delay, (Flags & 1) ? uint8(DamageArt::Miss) : Kind });
	}
	if (FMob* Striker = All.Find(Attacker))   // a monster or a minion
	{
		if (!Striker->bDead)
		{
			// a monster that attacks a hero turns to that hero first (walking is the only other thing that turns it)
			const FMob* Prey = (Flags & 2) ? nullptr : All.Find(Target);
			const AActor* Victim = !(Flags & 2) ? (Prey ? Prey->Actor.Get() : nullptr)
				: Target == OwnId ? static_cast<const AActor*>(Own) : static_cast<const AActor*>(OtherHeroes::Find(Target));
			if (AActor* Actor = Striker->Actor.Get(); Actor && Victim)
			{
				Actor->SetActorRotation(FRotator(0, (Victim->GetActorLocation() - Actor->GetActorLocation()).Rotation().Yaw, 0));
			}
			Striker->Anim = EAnim::Idle;       // so the clip starts again even when it already is the attack
			Play(*Striker, EAnim::Attack);
			Striker->AttackUntil = Now + 0.9;
		}
	}
}

float Mobs::Strike(APawn& Own, uint32 Attacker, const FVector& Target, bool bMiss)
{
	const FMob* Mob = All.Find(Attacker);
	const AActor* Actor = Mob && !Mob->bDead ? Mob->Actor.Get() : nullptr;
	if (!Actor || Mob->Type < 1 || Mob->Type > UE_ARRAY_COUNT(Breeds)) { return 0.f; }
	return ShotFx::Strike(Own, Breeds[Mob->Type - 1].Strike, Actor->GetActorLocation(), Target, bMiss, Actor->GetActorScale3D().Z, StrikeAfter);
}

void Mobs::Cast(uint32 Id, const FVector& At, float Seconds)
{
	FMob* Mob = All.Find(Id);
	AActor* Actor = Mob && !Mob->bDead ? Mob->Actor.Get() : nullptr;
	if (!Actor) { return; }
	Actor->SetActorRotation(FRotator(0, (At - Actor->GetActorLocation()).Rotation().Yaw, 0));
	Mob->StrikesAt = FPlatformTime::Seconds() + FMath::Max(0.f, Seconds - StrikeAfter);
}

void Mobs::Tick(float DeltaTime)
{
	const double Now = FPlatformTime::Seconds();
	for (auto It = All.CreateIterator(); It; ++It)
	{
		FMob& Mob = It->Value;
		AActor* Actor = Mob.Actor.Get();
		if (!Actor || Now - Mob.Heard > ForgetAfter)
		{
			if (Actor) { Actor->Destroy(); }
			It.RemoveCurrent();
			continue;
		}
		UWorld* World = Actor->GetWorld();
		const double Lift = CapsuleHalf * Actor->GetActorScale3D().Z;
		FVector Here = Actor->GetActorLocation();
		if (Now >= Mob.LandsAt)
		{
			Mob.ShownPercent = Mob.Percent;
			if (Mob.bDead) { Play(Mob, EAnim::Death); }
		}
		// a short squash when a hit lands
		if (const double Since = Now - Mob.LandsAt; Mob.LandsAt > 0 && Since >= 0 && Since < 0.35)
		{
			const float Shake = Since < 0.2 ? FMath::Sin(float(Since / 0.2) * UE_PI) : 0.f;
			if (USkeletalMeshComponent* Body = Mob.Mesh.Get())
			{
				Body->SetRelativeScale3D(FVector(1.f + 0.13f * Shake, 1.f + 0.13f * Shake, 1.f - 0.15f * Shake));
			}
		}
		if (!Mob.bDead)
		{
			if (Mob.Way.IsEmpty() && FVector::Dist2D(Here, TileWorld(Mob.Tile)) > 1.0)
			{
				Mob.Way.Add(Mob.Tile);
			}
			if (FVector::Dist2D(Here, TileWorld(Mob.Tile)) > TeleportBeyond)
			{
				Here = Ground(*World, TileWorld(Mob.Tile), Actor) + FVector(0, 0, Lift);
				Mob.Way.Reset();
			}
			else if (Now >= Mob.StartAt)
			{
				// What is left of the frame goes on to the next tile, so a corner does not slow the walk.
				double Left = (Mob.Way.Num() > 2 ? BehindSpeed : WalkSpeed) * DeltaTime;
				FVector Heading = FVector::ZeroVector;
				while (Left > 0 && Mob.Way.Num())
				{
					FVector Flat = TileWorld(Mob.Way[0]) - Here;
					Flat.Z = 0;
					const double Away = Flat.Size();
					const double Step = FMath::Min(Away, Left);
					if (Step > KINDA_SMALL_NUMBER)
					{
						Heading = Flat / Away;
						Here += Heading * Step;
						Mob.MovedAt = Now;
						Left -= Step;
					}
					if (Away - Step <= KINDA_SMALL_NUMBER)
					{
						Mob.Way.RemoveAt(0);
					}
				}
				if (!Heading.IsZero())
				{
					const FRotator Face(0, Heading.Rotation().Yaw, 0);
					Actor->SetActorRotation(FMath::RInterpTo(Actor->GetActorRotation(), Face, DeltaTime, 10.f));
				}
			}
			Here.Z = FMath::FInterpTo(Here.Z, Ground(*World, Here, Actor).Z + Lift, DeltaTime, 12.f);
			Actor->SetActorLocation(Here);
			if (Mob.StrikesAt > 0 && Now >= Mob.StrikesAt)
			{
				Mob.StrikesAt = 0;
				Mob.Anim = EAnim::Idle;            // so the clip starts again even when it already is the attack
				Play(Mob, EAnim::Attack);
				Mob.AttackUntil = Now + 0.9;
			}
			if (Now >= Mob.AttackUntil)
			{
				// The short grace keeps the walk clip running over a late report.
				Play(Mob, Now - Mob.MovedAt < 0.15 ? EAnim::Walk : EAnim::Idle);
			}
		}
	}
	for (int32 i = Pops.Num() - 1; i >= 0; --i)
	{
		if (Now - Pops[i].Born > 1.2)
		{
			Pops.RemoveAtSwap(i);
		}
	}
}

bool Mobs::LocationOf(uint32 Id, FVector& Out)
{
	const FMob* Mob = All.Find(Id);
	const AActor* Actor = Mob ? Mob->Actor.Get() : nullptr;
	if (!Actor)
	{
		return false;
	}
	Out = Actor->GetActorLocation();
	return true;
}

void Mobs::Visible(TArray<FView>& Out)
{
	for (const TPair<uint32, FMob>& Pair : All)
	{
		const FMob& Mob = Pair.Value;
		const AActor* Actor = Mob.Actor.Get();
		if (Actor && (!Mob.bDead || FPlatformTime::Seconds() < Mob.LandsAt) && Mob.Type >= 1)
		{
			const float Size = Actor->GetActorScale3D().Z;
			Out.Add({ Pair.Key, Actor->GetActorLocation() - FVector(0, 0, CapsuleHalf * Size), (Breeds[Mob.Type - 1].Tall + 14.f) * Size, 75.f * Size,
				Breeds[Mob.Type - 1].Name, Mob.ShownPercent });
		}
	}
}

void Mobs::Numbers(TArray<FNumber>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FPop& Pop : Pops)
	{
		if (Now >= Pop.Born) Out.Add({ Pop.Text, Pop.Where, float(Now - Pop.Born), Pop.Kind });
	}
}

uint32 Mobs::IdOf(const AActor* Actor)
{
	for (const TPair<uint32, FMob>& Pair : All)
	{
		if (Pair.Value.Actor.Get() == Actor)
		{
			return Pair.Key;
		}
	}
	return 0;
}

bool Mobs::TileOf(uint32 Id, FIntPoint& Tile)
{
	const FMob* Mob = All.Find(Id);
	if (!Mob || Mob->bDead)
	{
		return false;
	}
	Tile = Mob->Tile;
	return true;
}

bool Mobs::TypeOf(uint32 Id, uint8& Type)
{
	const FMob* Mob = All.Find(Id);
	if (!Mob) { return false; }
	Type = Mob->Type;
	return true;
}

void Mobs::Clear()
{
	for (TPair<uint32, FMob>& Pair : All)
	{
		if (AActor* Actor = Pair.Value.Actor.Get())
		{
			Actor->Destroy();
		}
	}
	All.Reset();
	Pops.Reset();
}
