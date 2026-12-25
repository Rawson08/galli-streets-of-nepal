// -GalliDriveTest[=a,b,...]: drive + walk QA along the road heading at QA teleports (1-based, default 43-47).
// Per stop: settle 3 s; spawn the UE template offroad car on the ground facing the stop's yaw and drive it at a fixed
// throttle for ~60 m (25 s cap), logging stop/stuck, max |pitch|/|roll|, frames with a wheel off the ground, frames
// with all wheels off, and every actor the car hits; then walk the on-foot pawn the same 60 m (20 s cap) logging
// blocking hits and stuck. Results: Saved/Tour/<stamp>/drive.txt (same folder as -GalliTour screenshots), then quit.
#include "GalliPlayerController.h"
#include "GalliVehicle.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"

#include "ChaosVehicleMovementComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "TimerManager.h"
#include "UnrealClient.h"
#include "GalliRoads.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#endif

struct FGalliDriveTestState
{
	TArray<int32> Stops;          // 0-based teleport indices
	int32 Cursor = -1;            // index into Stops
	int32 Phase = 0;              // 0 settle, 1 drive, 2 walk
	double PhaseStart = 0.0;
	FVector Start = FVector::ZeroVector;
	FVector Heading = FVector::ForwardVector;
	FVector LastPos = FVector::ZeroVector;
	double LastMoveTime = 0.0;
	double MaxPitch = 0.0, MaxRoll = 0.0, MaxDist = 0.0;
	int32 Frames = 0, FramesWheelOff = 0, FramesAllOff = 0;
	bool bStuck = false;
	bool bEnd = false;            // the road ran out (route end) before 60 m
	double NextTrace = 0.0;
	int32 RoadPart = INDEX_NONE;  // road part being followed
	TArray<FString> Trace;        // one row per second: local position, speed
	TMap<FString, int32> Hits;
	TArray<FString> Report;
};

namespace
{
	constexpr double GalliDriveDistCm = 6000.0;   // ~60 m along the road heading
	constexpr double GalliDriveMaxS = 25.0;
	constexpr double GalliWalkMaxS = 20.0;
	constexpr float GalliDriveThrottle = 0.45f;   // starting throttle; then held near GalliDriveKmh
	constexpr float GalliDriveKmh = 30.f;         // target speed
	constexpr float GalliLookAheadCm = 800.f;     // steer toward the road centreline 8 m ahead

	/** Road-following target: the centreline point GalliLookAheadCm ahead of Pos in the direction of Fwd (road agent
	 * 2026-10-14: holding a fixed compass heading drove cars off bending roads). False when no road within 15 m. */
	bool FollowTarget(const FVector& Pos, const FVector& Fwd, FVector& OutTarget, bool& bOutEnd, int32& InOutPart, float LookAheadCm = GalliLookAheadCm)
	{
		// Sticky road: keep to the part being followed (and the part it runs on into) instead of re-picking the nearest
		// centreline every frame, which turned onto side streets at junctions (stop 43, 2026-10-14). The first pick
		// strongly prefers the road aligned with the heading.
		const FGalliRoads& Roads = FGalliRoads::Get();
		FGalliRoadHit Hit;
		bOutEnd = false;
		if (!Roads.IsValid())
		{
			return false;
		}
		bool bHit = InOutPart != INDEX_NONE && Roads.Nearest(Pos, 600.f, &Fwd, Hit, 0.f, InOutPart);
		if (!bHit)
		{
			bHit = Roads.Nearest(Pos, 1500.f, &Fwd, Hit, 2000.f);
		}
		if (!bHit)
		{
			return false;
		}
		const bool bFwd = FVector::DotProduct(Hit.Dir, Fwd) >= 0.f;
		int32 TargetPart = Hit.Part;
		bool bTargetFwd = bFwd;
		OutTarget = Roads.LookAhead(Hit, bFwd, LookAheadCm, bOutEnd, &TargetPart, &bTargetFwd);
		InOutPart = Roads.AtPartEnd(Hit, bFwd) ? TargetPart : Hit.Part;  // past the end of this part: take the next one
		if (bOutEnd && FVector::Dist2D(OutTarget, Pos) > 400.f)
		{
			bOutEnd = false;  // the end is still ahead: keep going
		}
		return true;
	}

	FString HitList(const TMap<FString, int32>& Hits)
	{
		TArray<FString> Parts;
		for (const TPair<FString, int32>& H : Hits)
		{
			Parts.Add(FString::Printf(TEXT("%s x%d"), *H.Key, H.Value));
		}
		return Parts.Num() ? FString::Join(Parts, TEXT(", ")) : TEXT("none");
	}
}

void AGalliPlayerController::DriveTestBegin()
{
	FString Arg;
	TArray<int32> Stops;
	if (FParse::Value(FCommandLine::Get(), TEXT("GalliDriveTest="), Arg, false))
	{
		TArray<FString> Items;
		Arg.ParseIntoArray(Items, TEXT(","));
		for (const FString& S : Items)
		{
			const int32 V = FCString::Atoi(*S);
			if (Places.IsValidIndex(V - 1))
			{
				Stops.Add(V - 1);
			}
		}
	}
	if (Stops.Num() == 0)
	{
		for (int32 V = 43; V <= 47; ++V)
		{
			if (Places.IsValidIndex(V - 1))
			{
				Stops.Add(V - 1);
			}
		}
	}
	if (Stops.Num() == 0)
	{
		return;
	}
	DriveState = new FGalliDriveTestState();
	DriveState->Stops = Stops;
	DriveState->PhaseStart = FPlatformTime::Seconds() + 10.0;  // let the level stream in first
	DriveState->Report.Add(TEXT("stop\tname\tmode\tdist_m\ttime_s\tstuck\tmax_pitch_deg\tmax_roll_deg\twheel_off_frames\tall_off_frames\tframes\thits"));
}

void AGalliPlayerController::OnDriveHit(AActor* SelfActor, AActor* OtherActor, FVector NormalImpulse, const FHitResult& Hit)
{
	if (!DriveState || !OtherActor)
	{
		return;
	}
	// Ground contact under the wheels/feet is not a blocking hit: keep only hits whose normal is not mostly up.
	if (Hit.ImpactNormal.Z > 0.7f)
	{
		return;
	}
	FString Key = OtherActor->GetName() + (Hit.GetComponent() ? TEXT("/") + Hit.GetComponent()->GetName() : FString());
	if (const UInstancedStaticMeshComponent* Ism = Cast<UInstancedStaticMeshComponent>(Hit.GetComponent()))
	{
		// every .ginst actor's component is called "Trees": name the mesh and where the instance stands
		FTransform T;
		if (Ism->GetStaticMesh() && Ism->GetInstanceTransform(Hit.Item, T, true))
		{
			Key += FString::Printf(TEXT("[%s @%.0f,%.0f,%.0f]"), *Ism->GetStaticMesh()->GetName(), T.GetLocation().X, T.GetLocation().Y, T.GetLocation().Z);
		}
	}
	const int32 HitCount = ++DriveState->Hits.FindOrAdd(Key);
	if (HitCount <= 4)
	{
		const UStaticMeshComponent* MeshComponent = Cast<UStaticMeshComponent>(Hit.GetComponent());
		const FString MeshPath = MeshComponent && MeshComponent->GetStaticMesh() ? MeshComponent->GetStaticMesh()->GetPathName() : TEXT("none");
		UE_LOG(LogTemp, Display, TEXT("GALLI_QA_HIT phase=%d actor=%s mesh=%s E=%.3f N=%.3f Z=%.3f normal=(%.3f,%.3f,%.3f) face=%d"),
			DriveState->Phase, *Key, *MeshPath, Hit.ImpactPoint.Y / 100., Hit.ImpactPoint.X / 100., Hit.ImpactPoint.Z / 100.,
			Hit.ImpactNormal.Y, Hit.ImpactNormal.X, Hit.ImpactNormal.Z, Hit.FaceIndex);
	}

}

void AGalliPlayerController::OnWalkHit(UPrimitiveComponent* HitComp, AActor* OtherActor, UPrimitiveComponent* OtherComp,
	FVector NormalImpulse, const FHitResult& Hit)
{
	OnDriveHit(GetPawn(), OtherActor, NormalImpulse, Hit);
}

void AGalliPlayerController::DriveTestFinishStop(const TCHAR* Mode, double Seconds)
{
	FGalliDriveTestState& S = *DriveState;
	const int32 Index = S.Stops[S.Cursor];
	S.Report.Add(FString::Printf(TEXT("%d\t%s\t%s\t%.1f\t%.1f\t%s\t%.1f\t%.1f\t%d\t%d\t%d\t%s"), Index + 1, *Places[Index].Name,
		Mode, S.MaxDist / 100.0, Seconds, S.bStuck ? TEXT("STUCK") : S.bEnd ? TEXT("end") : TEXT("ok"), S.MaxPitch, S.MaxRoll, S.FramesWheelOff,
		S.FramesAllOff, S.Frames, *HitList(S.Hits)));
	UE_LOG(LogTemp, Display, TEXT("GALLIDRIVE %s"), *S.Report.Last());
	for (const FString& Row : S.Trace)
	{
		S.Report.Add(FString::Printf(TEXT("#trace\t%d\t%s\t%s"), Index + 1, Mode, *Row));  // t_s, east_m, north_m, z_m, kmh
	}
	S.Trace.Reset();
	S.RoadPart = INDEX_NONE;
	S.bEnd = false;
	S.NextTrace = 0.0;
	S.MaxPitch = S.MaxRoll = S.MaxDist = 0.0;
	S.Frames = S.FramesWheelOff = S.FramesAllOff = 0;
	S.bStuck = false;
	S.Hits.Reset();
}

bool AGalliPlayerController::DriveTestTick(float DeltaTime)
{
	if (!DriveState)
	{
		return false;
	}
	FGalliDriveTestState& S = *DriveState;
	const double Now = FPlatformTime::Seconds();
#if WITH_EDITOR
	// Before the first stop: wait for shader / asset compilation (first frames hitch for ~40 s in -game from the editor
	// build), like the screenshot tour does, so the 10 s settle is real play time.
	if (S.Cursor < 0 && ((GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0) ||
		FAssetCompilingManager::Get().GetNumRemainingAssets() > 0))
	{
		S.PhaseStart = FMath::Max(S.PhaseStart, Now + 5.0);
		return true;
	}
#endif
	if (Now < S.PhaseStart)
	{
		return true;
	}
	const double T = Now - S.PhaseStart;
	if (S.Cursor < 0 || (S.Phase == 0 && T < 0.0))
	{
		S.Cursor = 0;
		S.Phase = 0;
		S.PhaseStart = Now;
		TeleportTo(S.Stops[0]);
		return true;
	}
	const FGalliTeleport& Place = Places[S.Stops[S.Cursor]];
	const float Yaw = Place.Yaw < TNumericLimits<float>::Max() ? Place.Yaw : 0.f;
	if (S.Phase == 0)
	{
		if (T < 3.0)
		{
			return true;
		}
		// Spawn the template car on the ground at the stop, facing the stop's heading, and let it drive itself.
		FVector Ground;
		if (!RoadGroundAt(Place.Location, Ground))
		{
			Ground = GetPawn() ? GetPawn()->GetActorLocation() : Place.Location;
		}
		if (APawn* Foot = GetPawn())
		{
			Foot->SetActorEnableCollision(false);
			Foot->SetActorHiddenInGame(true);
		}
		S.Heading = FRotator(0.f, Yaw, 0.f).Vector();
		FActorSpawnParameters P;
		P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
		// -GalliDriveCar=<Name>: drive an AGalliVehicle spec (Data/vehicles_drivable.json) instead of the template car
		FString CarName;
		int32 SpecI = INDEX_NONE;
		if (FParse::Value(FCommandLine::Get(), TEXT("GalliDriveCar="), CarName))
		{
			const TArray<FGalliVehicleSpec>& Specs = AGalliVehicle::GetSpecs();
			SpecI = Specs.IndexOfByPredicate([&](const FGalliVehicleSpec& Sp) { return Sp.Name == CarName; });
		}
		DriveCar = SpecI != INDEX_NONE ? AGalliVehicle::SpawnVehicle(GetWorld(), SpecI, FTransform(FRotator(0.f, Yaw, 0.f), Ground))
			: CarClass ? GetWorld()->SpawnActor<APawn>(CarClass, Ground + FVector(0, 0, 60.f), FRotator(0.f, Yaw, 0.f), P) : nullptr;
		if (DriveCar)
		{
			DriveCar->OnActorHit.AddDynamic(this, &AGalliPlayerController::OnDriveHit);
			if (UChaosVehicleMovementComponent* Move = DriveCar->FindComponentByClass<UChaosVehicleMovementComponent>())
			{
				Move->SetRequiresControllerForInputs(false);
				Move->SetHandbrakeInput(false);
				Move->SetBrakeInput(0.f);
				Move->SetThrottleInput(GalliDriveThrottle);
			}
			S.Start = S.LastPos = DriveCar->GetActorLocation();
		}
		S.LastMoveTime = Now;
		S.Phase = 1;
		S.PhaseStart = Now;
		return true;
	}
	if (S.Phase == 1)
	{
		bool bDone = !DriveCar;
		if (DriveCar)
		{
			const FVector Pos = DriveCar->GetActorLocation();
			const FRotator R = DriveCar->GetActorRotation();
			S.MaxPitch = FMath::Max(S.MaxPitch, (double)FMath::Abs(R.Pitch));
			S.MaxRoll = FMath::Max(S.MaxRoll, (double)FMath::Abs(R.Roll));
			S.MaxDist = FMath::Max(S.MaxDist, FVector::Dist2D(Pos, S.Start));
			++S.Frames;
			if (const UChaosWheeledVehicleMovementComponent* W = DriveCar->FindComponentByClass<UChaosWheeledVehicleMovementComponent>())
			{
				int32 Off = 0;
				for (int32 i = 0; i < W->Wheels.Num(); ++i)
				{
					Off += W->GetWheelState(i).bInContact ? 0 : 1;
				}
				S.FramesWheelOff += Off > 0 ? 1 : 0;
				S.FramesAllOff += (W->Wheels.Num() > 0 && Off == W->Wheels.Num()) ? 1 : 0;
				// Follow the road: steer toward the centreline 8 m ahead, hold ~30 km/h (falls back to the stop heading
				// where no road centreline is within 15 m).
				if (UChaosVehicleMovementComponent* Move = DriveCar->FindComponentByClass<UChaosVehicleMovementComponent>())
				{
					const FVector Fwd = DriveCar->GetActorForwardVector();
					FVector Target;
					bool bEnd = false;
					float Err = FMath::FindDeltaAngleDegrees(R.Yaw, Yaw);
					if (FollowTarget(Pos, Fwd, Target, bEnd, S.RoadPart))
					{
						Err = FMath::FindDeltaAngleDegrees(R.Yaw, (Target - Pos).Rotation().Yaw);
						S.bEnd = S.bEnd || bEnd;
					}
					Move->SetSteeringInput(FMath::Clamp(Err / 25.f, -1.f, 1.f));
					const float Kmh = Move->GetForwardSpeed() * 0.036f;
					Move->SetThrottleInput(Kmh < GalliDriveKmh ? FMath::Clamp((GalliDriveKmh - Kmh) / 8.f, 0.15f, 1.f) : 0.f);
					Move->SetBrakeInput(Kmh > GalliDriveKmh + 5.f ? 0.3f : 0.f);
					if (T >= S.NextTrace)
					{
						S.NextTrace = T + 1.0;
						S.Trace.Add(FString::Printf(TEXT("%.1f\t%.2f\t%.2f\t%.2f\t%.0f"), T, Pos.Y / 100.0, Pos.X / 100.0, Pos.Z / 100.0, Kmh));
					}
				}
			}
			if (FVector::Dist(Pos, S.LastPos) > 50.0)
			{
				S.LastPos = Pos;
				S.LastMoveTime = Now;
			}
			if (T > 2.0 && Now - S.LastMoveTime > 3.0)
			{
				S.bStuck = true;
			}
			bDone = S.MaxDist >= GalliDriveDistCm || T > GalliDriveMaxS || S.bStuck || S.bEnd;
		}
		if (bDone)
		{
			DriveTestFinishStop(TEXT("drive"), T);
			if (DriveCar)
			{
				DriveCar->Destroy();
				DriveCar = nullptr;
			}
			// Walk the same path from the stop.
			if (APawn* Foot = GetPawn())
			{
				Foot->SetActorEnableCollision(true);
				Foot->SetActorHiddenInGame(false);
				TeleportTo(S.Stops[S.Cursor]);
				SetControlRotation(FRotator(0.f, Yaw, 0.f));
				if (ACharacter* C = Cast<ACharacter>(Foot))
				{
					C->GetCapsuleComponent()->OnComponentHit.AddUniqueDynamic(this, &AGalliPlayerController::OnWalkHit);
				}
				S.Start = S.LastPos = Foot->GetActorLocation();
			}
			S.LastMoveTime = Now;
			S.Phase = 2;
			S.PhaseStart = Now;
		}
		return true;
	}
	// Phase 2: walk.
	APawn* Foot = GetPawn();
	bool bDone = !Foot;
	if (Foot)
	{
		const FVector Pos = Foot->GetActorLocation();
		FVector Target;
		bool bEnd = false;
		FVector Dir = S.Heading;
		float WalkLookAheadCm = GalliLookAheadCm;
		FParse::Value(FCommandLine::Get(), TEXT("GalliWalkLookAheadCm="), WalkLookAheadCm);
		WalkLookAheadCm = FMath::Clamp(WalkLookAheadCm, 30.f, GalliLookAheadCm);
		if (FollowTarget(Pos, Foot->GetVelocity().Size2D() > 50.f ? Foot->GetVelocity().GetSafeNormal2D() : S.Heading, Target, bEnd, S.RoadPart, WalkLookAheadCm))
		{
			Dir = (Target - Pos).GetSafeNormal2D();
			S.bEnd = S.bEnd || bEnd;
		}
		Foot->AddMovementInput(Dir, 1.f);
		if (T >= S.NextTrace)
		{
			S.NextTrace = T + 1.0;
			S.Trace.Add(FString::Printf(TEXT("%.1f\t%.2f\t%.2f\t%.2f\t%.0f"), T, Pos.Y / 100.0, Pos.X / 100.0, Pos.Z / 100.0, Foot->GetVelocity().Size2D() * 0.036));
		}
		S.MaxDist = FMath::Max(S.MaxDist, FVector::Dist2D(Pos, S.Start));
		++S.Frames;
		if (FVector::Dist(Pos, S.LastPos) > 10.0)
		{
			S.LastPos = Pos;
			S.LastMoveTime = Now;
		}
		if (T > 1.0 && Now - S.LastMoveTime > 2.0)
		{
			S.bStuck = true;
		}
		bDone = S.MaxDist >= GalliDriveDistCm || T > GalliWalkMaxS || S.bStuck || S.bEnd;
	}
	if (bDone)
	{
		DriveTestFinishStop(TEXT("walk"), T);
		if (ACharacter* C = Cast<ACharacter>(Foot))
		{
			C->GetCapsuleComponent()->OnComponentHit.RemoveDynamic(this, &AGalliPlayerController::OnWalkHit);
		}
		++S.Cursor;
		if (S.Cursor >= S.Stops.Num())
		{
			FFileHelper::SaveStringArrayToFile(S.Report, *FPaths::Combine(TourDir(), TEXT("drive.txt")));
			delete DriveState;
			DriveState = nullptr;
			FTimerHandle H;
			GetWorldTimerManager().SetTimer(H, [this]() { ConsoleCommand(TEXT("quit")); }, 2.0f, false);
			return false;
		}
		S.Phase = 0;
		S.PhaseStart = Now;
		TeleportTo(S.Stops[S.Cursor]);
	}
	return true;
}

void AGalliPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	delete DriveState;
	DriveState = nullptr;
	VehicleTestEnd();
	Super::EndPlay(EndPlayReason);
}
