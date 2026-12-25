// -GalliVehicleTest[=stop]: drivable-vehicle QA (AGalliVehicle, Data/vehicles_drivable.json).
// At QA teleport `stop` (1-based, default 45: Traffic Chowk main street) for the UE template car and every spec:
// spawn on the road surface facing the stop heading, settle 1.5 s, full throttle 5 s holding the heading; log distance,
// top speed, wheel contact (frames with all wheels down / all wheels off), max pitch / roll, hits. Then the play-path
// checks: F next to the nearest parked drivable (swaps the parked instance for a pawn) and C after Shift+C selection,
// each driven 3 s and left again with F. Results: Saved/Tour/<stamp>/vehicles.txt, then quit.
#include "GalliPlayerController.h"

#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GalliVehicle.h"
#include "GameFramework/Character.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "TimerManager.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#endif

struct FGalliVehicleTestState
{
	int32 Stop = 44;
	TArray<FString> Jobs;   // "template", "spec:<i>", "parked", "ckey:<i>"
	int32 Job = -1;
	int32 Phase = -1;       // -1 wait for compile + settle, 0 setup, 1 settle, 2 throttle
	double PhaseStart = 0.0;
	FVector Start = FVector::ZeroVector;
	float Yaw = 0.f;
	double SpawnZ = 0.0, GroundZ = 0.0;
	double MaxDist = 0.0, MaxKmh = 0.0, MaxPitch = 0.0, MaxRoll = 0.0;
	int32 Frames = 0, FramesAllDown = 0, FramesAllOff = 0, SettleAllDown = 0, SettleFrames = 0;
	FString Label, Note;
	TMap<FString, int32> Hits;
	TArray<FString> Report;
	bool bPossessed = false;
	bool bShot = false;
};

namespace
{
	constexpr double GalliVehSettleS = 1.5;
	constexpr double GalliVehThrottleS = 5.0;
	constexpr double GalliVehPlayS = 3.0;

	UChaosWheeledVehicleMovementComponent* MoveOf(APawn* P)
	{
		return P ? P->FindComponentByClass<UChaosWheeledVehicleMovementComponent>() : nullptr;
	}
}

bool AGalliPlayerController::RoadGroundAt(const FVector& XY, FVector& OutGround) const
{
	// Top-down trace that skips pawns and instanced props (tree canopies, poles, parked vehicles, bikes): those are all
	// ISM components; roads, footpaths and the landscape are not.
	FCollisionQueryParams Q(SCENE_QUERY_STAT(GalliRoadGround), false);
	for (TActorIterator<APawn> It(GetWorld()); It; ++It)
	{
		Q.AddIgnoredActor(*It);
	}
	FVector Start(XY.X, XY.Y, 300000.0);
	const FVector End(XY.X, XY.Y, -10000.0);
	for (int32 i = 0; i < 16; ++i)
	{
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Q))
		{
			return false;
		}
		if (Cast<UInstancedStaticMeshComponent>(Hit.GetComponent()))
		{
			Q.AddIgnoredComponent(Hit.GetComponent());
			continue;
		}
		OutGround = Hit.ImpactPoint;
		return true;
	}
	return false;
}

void AGalliPlayerController::OnVehTestHit(AActor* SelfActor, AActor* OtherActor, FVector NormalImpulse, const FHitResult& Hit)
{
	if (!VehState || !OtherActor || Hit.ImpactNormal.Z > 0.7f)
	{
		return;  // ground contact is not a blocking hit
	}
	VehState->Hits.FindOrAdd(OtherActor->GetName() + (Hit.GetComponent() ? TEXT("/") + Hit.GetComponent()->GetName() : FString())) += 1;
}

void AGalliPlayerController::VehicleTestBegin()
{
	if (Places.Num() == 0)
	{
		UE_LOG(LogTemp, Error, TEXT("GALLIVEHTEST no teleports (Data/teleports.json missing): test skipped"));
		FTimerHandle H;
		GetWorldTimerManager().SetTimer(H, [this]() { ConsoleCommand(TEXT("quit")); }, 2.0f, false);
		return;
	}
	VehState = new FGalliVehicleTestState();
	int32 Stop = 45;
	FParse::Value(FCommandLine::Get(), TEXT("GalliVehicleTest="), Stop);
	VehState->Stop = Places.IsValidIndex(Stop - 1) ? Stop - 1 : 0;
	VehState->Jobs.Add(TEXT("template"));
	const TArray<FGalliVehicleSpec>& Specs = AGalliVehicle::GetSpecs();
	FString Only;
	FParse::Value(FCommandLine::Get(), TEXT("GalliVehicleTestOnly="), Only, false);  // e.g. Swift,RX100
	for (int32 i = 0; i < Specs.Num(); ++i)
	{
		if (Only.IsEmpty() || Only.Contains(Specs[i].Name))
		{
			VehState->Jobs.Add(FString::Printf(TEXT("spec:%d"), i));
		}
	}
	VehState->Jobs.Add(TEXT("parked"));
	VehState->Jobs.Add(TEXT("parkedcar"));
	if (Specs.Num() > 0)
	{
		VehState->Jobs.Add(FString::Printf(TEXT("ckey:%d"), Specs.Num() - 1));
	}
	VehState->PhaseStart = FPlatformTime::Seconds();
	VehState->Report.Add(TEXT("job\tvehicle\tdist_m\ttop_kmh\tsettle_all_down_pct\tdrive_all_down_pct\tall_off_frames\tframes\tmax_pitch\tmax_roll\tspawn_minus_ground_cm\tfinal_minus_ground_cm\tnote\thits"));
	UE_LOG(LogTemp, Display, TEXT("GALLIVEHTEST %d job(s) at stop %d (%s)"), VehState->Jobs.Num(), VehState->Stop + 1,
		Places.IsValidIndex(VehState->Stop) ? *Places[VehState->Stop].Name : TEXT("?"));
}

void AGalliPlayerController::VehicleTestEnd()
{
	delete VehState;
	VehState = nullptr;
}

bool AGalliPlayerController::VehicleTestTick(float DeltaTime)
{
	if (!VehState)
	{
		return false;
	}
	FGalliVehicleTestState& S = *VehState;
	const double Now = FPlatformTime::Seconds();
	if (S.Phase == -1)
	{
#if WITH_EDITOR
		if ((GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0) ||
			FAssetCompilingManager::Get().GetNumRemainingAssets() > 0)
		{
			S.PhaseStart = Now;
			return true;
		}
#endif
		if (S.Job < 0)
		{
			S.Job = 0;
			TeleportTo(S.Stop);  // let the stop stream in
			S.PhaseStart = Now;
			return true;
		}
		if (Now - S.PhaseStart < 10.0)
		{
			return true;
		}
		S.Phase = 0;
	}
	const FGalliTeleport& Place = Places[S.Stop];
	const float PlaceYaw = Place.Yaw < TNumericLimits<float>::Max() ? Place.Yaw : 0.f;
	const TArray<FGalliVehicleSpec>& Specs = AGalliVehicle::GetSpecs();
	const FString Job = S.Jobs[S.Job];

	if (S.Phase == 0)
	{
		// back on foot at the stop
		if (APawn* Cur = GetPawn())
		{
			if (IsVehicle(Cur))
			{
				ToggleVehicle();
			}
		}
		TeleportTo(S.Stop);
		SetControlRotation(FRotator(0.f, PlaceYaw, 0.f));
		S.Label = Job;
		S.Note.Reset();
		S.bPossessed = false;
		VehTestCar = nullptr;
		FVector Ground = Place.Location;
		RoadGroundAt(Place.Location, Ground);
		S.GroundZ = Ground.Z;
		const FTransform At(FRotator(0.f, PlaceYaw, 0.f), Ground);
		APawn* Foot = GetPawn();
		if (Job == TEXT("template") || Job.StartsWith(TEXT("spec:")))
		{
			if (Foot)
			{
				Foot->SetActorEnableCollision(false);  // the car must not land on the walker
				Foot->SetActorHiddenInGame(true);
			}
			if (Job == TEXT("template"))
			{
				FActorSpawnParameters P;
				P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
				VehTestCar = CarClass ? GetWorld()->SpawnActor<APawn>(CarClass, Ground + FVector(0, 0, 60.f), At.Rotator(), P) : nullptr;
				S.Label = TEXT("Offroad (UE template)");
			}
			else
			{
				const int32 I = FCString::Atoi(*Job.Mid(5));
				VehTestCar = AGalliVehicle::SpawnVehicle(GetWorld(), I, At);
				S.Label = Specs.IsValidIndex(I) ? Specs[I].Name : Job;
			}
			if (VehTestCar)
			{
				// drive it as the player does (a locally controlled vehicle wakes from Chaos sleep on throttle)
				Possess(VehTestCar);
				S.bPossessed = true;
			}
		}
		else if (Job.StartsWith(TEXT("parked")) && Foot)
		{
			UInstancedStaticMeshComponent* Ism = nullptr;
			int32 Inst = INDEX_NONE;
			FTransform Xf;
			double D = 0.0;
			const int32 Spec = FindParked(Foot->GetActorLocation(), 30000.0, Ism, Inst, Xf, D, Job == TEXT("parkedcar"));
			if (Spec != INDEX_NONE)
			{
				// stand beside it (driver's side), then F
				const FVector Side = Xf.GetRotation().GetRightVector() * 200.f;
				Foot->SetActorLocation(Xf.GetLocation() + Side + FVector(0, 0, 120.f), false, nullptr, ETeleportType::TeleportPhysics);
				ToggleVehicle();
				VehTestCar = GetPawn() && IsVehicle(GetPawn()) ? GetPawn() : nullptr;
				S.bPossessed = VehTestCar != nullptr;
				S.Label = FString::Printf(TEXT("F->parked %s"), *Specs[Spec].Name);
				S.Note = FString::Printf(TEXT("parked found %.0f m from stop"), D / 100.0);
				S.GroundZ = Xf.GetLocation().Z;
			}
			else
			{
				S.Note = TEXT("no parked drivable within 300 m");
			}
		}
		else if (Job.StartsWith(TEXT("ckey:")) && Foot)
		{
			const int32 I = FCString::Atoi(*Job.Mid(5));
			for (int32 k = 0; k <= Specs.Num() && CarChoice != I + 1; ++k)
			{
				CycleCar();  // Shift+C
			}
			SpawnCar();  // C
			ToggleVehicle();  // F
			VehTestCar = GetPawn() && IsVehicle(GetPawn()) ? GetPawn() : nullptr;
			S.bPossessed = VehTestCar != nullptr;
			S.Label = FString::Printf(TEXT("Shift+C,C,F %s"), Specs.IsValidIndex(I) ? *Specs[I].Name : TEXT("?"));
			if (VehTestCar)
			{
				FVector G;
				if (RoadGroundAt(VehTestCar->GetActorLocation(), G))
				{
					S.GroundZ = G.Z;
				}
			}
		}
		if (VehTestCar)
		{
			VehTestCar->OnActorHit.AddUniqueDynamic(this, &AGalliPlayerController::OnVehTestHit);
			if (UChaosWheeledVehicleMovementComponent* M = MoveOf(VehTestCar))
			{
				M->SetRequiresControllerForInputs(false);
				M->SetHandbrakeInput(false);
				M->SetBrakeInput(0.f);
				M->SetThrottleInput(0.f);
			}
			S.Start = VehTestCar->GetActorLocation();
			S.SpawnZ = S.Start.Z;
			S.Yaw = VehTestCar->GetActorRotation().Yaw;
		}
		S.MaxDist = S.MaxKmh = S.MaxPitch = S.MaxRoll = 0.0;
		S.Frames = S.FramesAllDown = S.FramesAllOff = S.SettleAllDown = S.SettleFrames = 0;
		S.Hits.Reset();
		S.bShot = false;
		S.Phase = 1;
		S.PhaseStart = Now;
		return true;
	}

	const double T = Now - S.PhaseStart;
	UChaosWheeledVehicleMovementComponent* M = MoveOf(VehTestCar);
	int32 Down = 0, NW = 0;
	if (M)
	{
		NW = M->Wheels.Num();
		for (int32 i = 0; i < NW; ++i)
		{
			Down += M->GetWheelState(i).bInContact ? 1 : 0;
		}
	}
	const double DriveS = (Job == TEXT("template") || Job.StartsWith(TEXT("spec:"))) ? GalliVehThrottleS : GalliVehPlayS;
	if (S.Phase == 1)
	{
		++S.SettleFrames;
		S.SettleAllDown += (NW > 0 && Down == NW) ? 1 : 0;
		if (T >= GalliVehSettleS || !VehTestCar)
		{
			S.Phase = 2;
			S.PhaseStart = Now;
			if (M)
			{
				M->SetThrottleInput(1.f);
			}
		}
		return true;
	}
	// Phase 2: throttle
	bool bDone = !VehTestCar || T >= DriveS;
	if (VehTestCar)
	{
		const FVector Pos = VehTestCar->GetActorLocation();
		const FRotator R = VehTestCar->GetActorRotation();
		S.MaxDist = FMath::Max(S.MaxDist, FVector::Dist2D(Pos, S.Start));
		S.MaxPitch = FMath::Max(S.MaxPitch, (double)FMath::Abs(R.Pitch));
		S.MaxRoll = FMath::Max(S.MaxRoll, (double)FMath::Abs(R.Roll));
		++S.Frames;
		S.FramesAllDown += (NW > 0 && Down == NW) ? 1 : 0;
		S.FramesAllOff += (NW > 0 && Down == 0) ? 1 : 0;
		if (M && (S.Frames % 60) == 1)
		{
			const FWheelStatus& W0 = M->GetWheelState(0);
			const UChaosVehicleWheel* CW = M->Wheels.Num() ? M->Wheels[0].Get() : nullptr;
			UE_LOG(LogTemp, Display, TEXT("GALLIVEHDBG %s t=%.1f z=%.1f kmh=%.1f rpm=%.0f gear=%d thr=%.2f w0 contact=%d susp=%.1f radius=%.1f angvel=%.2f hitz=%.1f"),
				*S.Label, T, Pos.Z, M->GetForwardSpeed() * 0.036f, M->GetEngineRotationSpeed(), M->GetCurrentGear(), M->GetThrottleInput(),
				W0.bInContact ? 1 : 0, CW ? CW->GetSuspensionOffset() : -1.f, CW ? CW->GetWheelRadius() : -1.f,
				CW ? CW->GetWheelAngularVelocity() : 0.f, W0.ContactPoint.Z);
			if (UGalliVehicleMovement* GM = Cast<UGalliVehicleMovement>(M))
			{
				UE_LOG(LogTemp, Display, TEXT("GALLIVEHDBG   %s"), *GM->DebugState());
			}
		}
		if (M)
		{
			S.MaxKmh = FMath::Max(S.MaxKmh, (double)M->GetForwardSpeed() * 0.036);
			M->SetThrottleInput(1.f);
			M->SetSteeringInput(FMath::Clamp(FMath::FindDeltaAngleDegrees(R.Yaw, S.Yaw) / 30.f, -1.f, 1.f));
		}
	}
	if (!bDone)
	{
		if (!S.bShot && T > 2.0 && VehTestCar)
		{
			// chase-camera shot while driving: body / wheel fit, ride height, bike lean
			S.bShot = true;
			FScreenshotRequest::RequestScreenshot(FPaths::Combine(TourDir(), FString::Printf(TEXT("veh_%02d_%s.png"), S.Job,
				*S.Label.Replace(TEXT(" "), TEXT("_")).Replace(TEXT(","), TEXT("")).Replace(TEXT(">"), TEXT("")))), false, false);
		}
		return true;
	}
	TArray<FString> HitParts;
	for (const TPair<FString, int32>& H : S.Hits)
	{
		HitParts.Add(FString::Printf(TEXT("%s x%d"), *H.Key, H.Value));
	}
	const double FinalZ = VehTestCar ? VehTestCar->GetActorLocation().Z : 0.0;
	S.Report.Add(FString::Printf(TEXT("%s\t%s\t%.1f\t%.0f\t%.0f\t%.0f\t%d\t%d\t%.1f\t%.1f\t%.0f\t%.0f\t%s\t%s"), *Job, *S.Label, S.MaxDist / 100.0,
		S.MaxKmh, S.SettleFrames ? 100.0 * S.SettleAllDown / S.SettleFrames : 0.0, S.Frames ? 100.0 * S.FramesAllDown / S.Frames : 0.0,
		S.FramesAllOff, S.Frames, S.MaxPitch, S.MaxRoll, VehTestCar ? S.SpawnZ - S.GroundZ : 0.0, VehTestCar ? FinalZ - S.GroundZ : 0.0,
		VehTestCar ? *S.Note : *(S.Note.IsEmpty() ? FString(TEXT("NO VEHICLE")) : S.Note),
		HitParts.Num() ? *FString::Join(HitParts, TEXT(", ")) : TEXT("none")));
	UE_LOG(LogTemp, Display, TEXT("GALLIVEHTEST %s"), *S.Report.Last());
	if (VehTestCar)
	{
		if (S.bPossessed && GetPawn() == VehTestCar)
		{
			ToggleVehicle();  // F out
			if (GetPawn() == VehTestCar)
			{
				S.Report.Last() += TEXT("\tF-out FAILED");
			}
		}
		VehTestCar->Destroy();
		VehTestCar = nullptr;
	}
	if (APawn* Foot = GetPawn())
	{
		Foot->SetActorEnableCollision(true);
		Foot->SetActorHiddenInGame(false);
	}
	++S.Job;
	if (S.Job >= S.Jobs.Num())
	{
		FFileHelper::SaveStringArrayToFile(S.Report, *FPaths::Combine(TourDir(), TEXT("vehicles.txt")));
		VehicleTestEnd();
		FTimerHandle H;
		GetWorldTimerManager().SetTimer(H, [this]() { ConsoleCommand(TEXT("quit")); }, 2.0f, false);
		return false;
	}
	S.Phase = 0;
	return true;
}
