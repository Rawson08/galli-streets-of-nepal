#include "GalliPlayerController.h"

#include "EnhancedInputSubsystems.h"
#include "InputMappingContext.h"
#include "Components/InputComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/ConstructorHelpers.h"
#include "UnrealClient.h"
#include "Camera/CameraActor.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "GameFramework/SpectatorPawn.h"
#include "GalliHUD.h"
#include "GalliVehicle.h"
#include "GalliRoads.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "TimerManager.h"
#include "GameFramework/GameModeBase.h"
#include "Serialization/JsonWriter.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#endif

AGalliPlayerController::AGalliPlayerController()
{
	static ConstructorHelpers::FClassFinder<APawn> Car(TEXT("/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar"));
	CarClass = Car.Class;
	static ConstructorHelpers::FObjectFinder<UInputMappingContext> Foot(TEXT("/Game/Input/IMC_Default"));
	static ConstructorHelpers::FObjectFinder<UInputMappingContext> FootLook(TEXT("/Game/Input/IMC_MouseLook"));
	static ConstructorHelpers::FObjectFinder<UInputMappingContext> Drive(TEXT("/Game/VehicleTemplate/Input/IMC_Vehicle_Default"));
	static ConstructorHelpers::FObjectFinder<UInputMappingContext> DriveLook(TEXT("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook"));
	FootContext = Foot.Object;
	FootLookContext = FootLook.Object;
	CarContext = Drive.Object;
	CarLookContext = DriveLook.Object;
}

void AGalliPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (!FParse::Param(FCommandLine::Get(), TEXT("GalliPublicReview")))
	{
		LoadTeleports();
	}
	ShowHelp();
	// Opt-in public review never enters Tours, drive tests or private-place loading.
	if (FParse::Param(FCommandLine::Get(), TEXT("GalliPublicReview")))
	{
		UE_LOG(LogTemp, Display, TEXT("GALLIPUBLICREVIEW caller skipped private place loading; places=%d"), Places.Num());
		if (FParse::Param(FCommandLine::Get(), TEXT("GalliPublicReviewSmoke")))
		{
			FString Output;
			const bool HasOutput = FParse::Value(FCommandLine::Get(), TEXT("GalliPublicReviewOutput="), Output) && !Output.IsEmpty();
			Output = FPaths::ConvertRelativePathToFull(Output); FPaths::NormalizeFilename(Output); FPaths::CollapseRelativeDirectories(Output);
			if (!HasOutput || !Output.StartsWith((FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir())/TEXT("QA/")), ESearchCase::IgnoreCase) || !IFileManager::Get().DirectoryExists(*FPaths::GetPath(Output)) || IFileManager::Get().FileExists(*(Output + TEXT(".png"))) || IFileManager::Get().FileExists(*(Output + TEXT(".json"))))
			{
				UE_LOG(LogTemp, Error, TEXT("GALLIPUBLICREVIEW requires a new output prefix in an existing inbox directory"));
				FPlatformMisc::RequestExit(false); return;
			}
			FTimerHandle Warm;
			GetWorldTimerManager().SetTimer(Warm, FTimerDelegate::CreateWeakLambda(this, [this, Output]()
			{
				auto R = MakeShared<FJsonObject>(); APawn* P = GetPawn().Get(); auto* C = Cast<ACharacter>(P);
				R->SetStringField(TEXT("map"), GetWorld()->GetMapName());
				R->SetNumberField(TEXT("controller_private_place_count"), Places.Num());
				const auto ReviewHUD = GetHUD();
				R->SetStringField(TEXT("hud_class"), ReviewHUD ? ReviewHUD->GetClass()->GetPathName() : TEXT("none"));
				R->SetStringField(TEXT("url_portal"), GetWorld()->URL.Portal);
				R->SetStringField(TEXT("game_mode_class"), GetWorld()->GetAuthGameMode() ? GetWorld()->GetAuthGameMode()->GetClass()->GetPathName() : TEXT("none"));
				R->SetStringField(TEXT("pawn_class"), P ? P->GetClass()->GetPathName() : TEXT("none"));
				R->SetStringField(TEXT("pawn_location_cm"), P ? P->GetActorLocation().ToString() : TEXT("none"));
				R->SetStringField(TEXT("pawn_rotation"), P ? P->GetActorRotation().ToString() : TEXT("none"));
				R->SetStringField(TEXT("velocity_cm_s"), P ? P->GetVelocity().ToString() : TEXT("none"));
				auto* Movement = C ? C->GetCharacterMovement() : nullptr;
				R->SetNumberField(TEXT("movement_mode"), Movement ? static_cast<int32>(Movement->MovementMode.GetValue()) : -1);
				R->SetBoolField(TEXT("floor_blocking_hit"), Movement && Movement->CurrentFloor.bBlockingHit);
				R->SetBoolField(TEXT("floor_walkable"), Movement && Movement->CurrentFloor.bWalkableFloor);
				R->SetNumberField(TEXT("floor_dist_cm"), Movement ? Movement->CurrentFloor.FloorDist : -1);
				R->SetNumberField(TEXT("capsule_radius_cm"), C ? C->GetCapsuleComponent()->GetScaledCapsuleRadius() : -1);
				R->SetNumberField(TEXT("capsule_half_height_cm"), C ? C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : -1);
				R->SetBoolField(TEXT("private_place_loading_bypassed"), true);
				FScreenshotRequest::RequestScreenshot(Output + TEXT(".png"), false, false);
				FTimerHandle Finish;
				GetWorldTimerManager().SetTimer(Finish, FTimerDelegate::CreateWeakLambda(this, [Output, R]()
				{
					R->SetBoolField(TEXT("screenshot_present"), IFileManager::Get().FileSize(*(Output + TEXT(".png"))) > 8);
					R->SetStringField(TEXT("limit"), TEXT("Timed startup capture only; shader readiness, portal placement, free play and image content require separate verification."));
					FString Text; auto Writer = TJsonWriterFactory<>::Create(&Text); FJsonSerializer::Serialize(R, Writer);
					const bool Saved = FFileHelper::SaveStringToFile(Text, *(Output + TEXT(".json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
					UE_LOG(LogTemp, Display, TEXT("GALLIPUBLICREVIEW report_saved=%d output=%s"), Saved, *Output);
					FPlatformMisc::RequestExit(false);
				}), 5.f, false);
			}), 20.f, false);
		}
		return;
	}
	int32 N = 0;
	if (FParse::Value(FCommandLine::Get(), TEXT("GalliTour="), N) || FParse::Param(FCommandLine::Get(), TEXT("GalliTour")))
	{
		bTour = Places.Num() > 0;
		TourCount = N > 0 ? FMath::Min(N, Places.Num()) : Places.Num();
		int32 Start = 1;  // -GalliTourStart=K (1-based) to begin the tour at stop K
		if (FParse::Value(FCommandLine::Get(), TEXT("GalliTourStart="), Start) && Start > 1)
		{
			TourIndex = FMath::Min(Start, Places.Num()) - 2;
			TourCount = FMath::Min(TourIndex + 1 + TourCount, Places.Num());
		}
		TourPhaseStart = FPlatformTime::Seconds();
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("GalliDriveTest")) || FCString::Strifind(FCommandLine::Get(), TEXT("GalliDriveTest=")))
	{
		DriveTestBegin();  // Private/GalliDriveTest.cpp
	}
	else if (FParse::Param(FCommandLine::Get(), TEXT("GalliVehicleTest")) || FCString::Strifind(FCommandLine::Get(), TEXT("GalliVehicleTest=")))
	{
		VehicleTestBegin();  // Private/GalliVehicleTest.cpp
	}
}

void AGalliPlayerController::PlayerTick(float DeltaTime)
{
	Super::PlayerTick(DeltaTime);
	UpdateEngineAudio();
	UpdateFly(DeltaTime);
	if (DriveTestTick(DeltaTime))
	{
		return;  // -GalliDriveTest runs instead of the screenshot tour
	}
	if (VehicleTestTick(DeltaTime))
	{
		return;  // -GalliVehicleTest likewise
	}
	if (!bTour)
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
#if WITH_EDITOR
	// Let shaders and streaming settle before the first place (first run compiles thousands of shaders). Freshly
	// (re)imported textures/meshes also compile asynchronously in -game from an editor build and render as the grey
	// default texture until done (tour 20261013_130442: every street vehicle untextured), so wait for those too.
	if (TourWaitStart <= 0.0)
	{
		TourWaitStart = Now;
	}
	// Capped at 5 min: a fresh project copy (new path) kept the safe-copy test waiting indefinitely (2026-10-13).
	if (!bTourStarted && Now - TourWaitStart < 300.0 &&
		((GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0) ||
		 FAssetCompilingManager::Get().GetNumRemainingAssets() > 0))
	{
		TourPhaseStart = Now;
		return;
	}
#endif
	if (!bTourStarted)
	{
		if (Now - TourPhaseStart > 10.0)
		{
			bTourStarted = true;
			TourStep();
		}
		return;
	}
	// 3 s to settle after a teleport, average 4 s of frames, ground screenshot,
	// then an aerial view of the same place for 3 s, aerial screenshot, next place.
	const double T = Now - TourPhaseStart;
	if (!bTourAerial)
	{
		if (T > 3.0 && T <= 7.0)
		{
			FrameTimeSum += DeltaTime;
			++FrameCount;
		}
		else if (T > 7.0 && !bTourShotRequested && FrameCount < 60 && SettleRetries < 8)
		{
			++SettleRetries;  // capped: a slow machine (<15 fps) would otherwise retry forever
			// Streaming hitch after the teleport (first stop of a run): nothing was measured and the landscape/road LODs
			// were still loading (0.0 fps + grass over roads in tour 20261013_115732). Restart the settle window.
			FrameTimeSum = 0.0;
			FrameCount = 0;
			TourPhaseStart = Now - 2.0;
		}
		else if (T > 7.0 && !bTourShotRequested)
		{
			SettleRetries = 0;
			// The capture happens at the end of a later frame, so request it and wait before moving the camera.
			const FString Dir = TourDir();
			FScreenshotRequest::RequestScreenshot(FPaths::Combine(Dir, FString::Printf(TEXT("%02d_%s.png"), TourIndex + 1, *TourSafeName())), false, false);
			bTourShotRequested = true;
		}
		else if (T > 8.0)
		{
			bTourShotRequested = false;
			if (!TourCamera)
			{
				TourCamera = GetWorld()->SpawnActor<ACameraActor>();
			}
			const FVector At = GetPawn() ? GetPawn()->GetActorLocation() : Places[TourIndex].Location;
			TourCamera->SetActorLocationAndRotation(At + FVector(-22000.0, -14000.0, 26000.0), FRotator(-45.f, 32.f, 0.f));
			SetViewTarget(TourCamera);
			bTourAerial = true;
			TourPhaseStart = Now;
		}
	}
	else if (T > 3.0 && !bTourShotRequested)
	{
		const FString Dir = TourDir();
		FScreenshotRequest::RequestScreenshot(FPaths::Combine(Dir, FString::Printf(TEXT("%02d_%s_aerial.png"), TourIndex + 1, *TourSafeName())), false, false);
		bTourShotRequested = true;
	}
	else if (T > 4.0)
	{
		bTourShotRequested = false;
		bTourAerial = false;
		SetViewTarget(GetPawn());
		TourStep();
	}
}

FString AGalliPlayerController::TourDir() const
{
	// One folder per run: screenshots are not reliably overwritten in place.
	static const FString Stamp = FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S"));
	return FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Tour"), Stamp));
}

FString AGalliPlayerController::TourSafeName() const
{
	return Places.IsValidIndex(TourIndex) ? Places[TourIndex].Name.Replace(TEXT(" "), TEXT("_")).Replace(TEXT("/"), TEXT("-")) : FString();
}

void AGalliPlayerController::TourStep()
{
	const FString Dir = TourDir();
	if (TourIndex >= 0 && bTourVisited)
	{
		const double Fps = FrameCount > 0 ? FrameCount / FrameTimeSum : 0.0;
		TourReport.Add(FString::Printf(TEXT("%d\t%s\t%.1f fps"), TourIndex + 1, *Places[TourIndex].Name, Fps));
		UE_LOG(LogTemp, Display, TEXT("GALLITOUR %s"), *TourReport.Last());
	}
	++TourIndex;
	if (TourIndex >= TourCount)
	{
		FFileHelper::SaveStringArrayToFile(TourReport, *FPaths::Combine(Dir, TEXT("fps.txt")));
		bTour = false;
		FTimerHandle H;
		GetWorldTimerManager().SetTimer(H, [this]() { ConsoleCommand(TEXT("quit")); }, 2.0f, false);
		return;
	}
	TeleportTo(TourIndex);
	bTourVisited = true;
	const float StopYaw = Places[TourIndex].Yaw;
	SetControlRotation(FRotator(-12.f, StopYaw < TNumericLimits<float>::Max() ? StopYaw : 30.f * TourIndex, 0.f));
	TourPhaseStart = FPlatformTime::Seconds();
	FrameTimeSum = 0.0;
	FrameCount = 0;
}

void AGalliPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	InputComponent->BindKey(EKeys::F, IE_Pressed, this, &AGalliPlayerController::ToggleVehicle);
	InputComponent->BindKey(FInputChord(EKeys::C, false, false, false, false), IE_Pressed, this, &AGalliPlayerController::SpawnCar);
	InputComponent->BindKey(FInputChord(EKeys::C, true, false, false, false), IE_Pressed, this, &AGalliPlayerController::CycleCar);
	InputComponent->BindKey(FInputChord(EKeys::T, false, false, false, false), IE_Pressed, this, &AGalliPlayerController::NextPlace);
	InputComponent->BindKey(FInputChord(EKeys::T, true, false, false, false), IE_Pressed, this, &AGalliPlayerController::PrevPlace);
	InputComponent->BindKey(EKeys::H, IE_Pressed, this, &AGalliPlayerController::ShowHelp);
	InputComponent->BindKey(EKeys::G, IE_Pressed, this, &AGalliPlayerController::Horn);
	InputComponent->BindKey(EKeys::V, IE_Pressed, this, &AGalliPlayerController::ToggleFly);
	{
		FInputKeyBinding Mb(FInputChord(EKeys::M), IE_Pressed);
		Mb.KeyDelegate.GetDelegateForManualSet().BindWeakLambda(this, [this]() { if (AGalliHUD* Hud = GetHUD<AGalliHUD>()) { Hud->ToggleZoom(); } });
		InputComponent->KeyBindings.Add(Mb);
		FInputKeyBinding Tb(FInputChord(EKeys::X), IE_Pressed);
		Tb.KeyDelegate.GetDelegateForManualSet().BindWeakLambda(this, [this]() { if (AGalliHUD* Hud = GetHUD<AGalliHUD>()) { Hud->ToggleMap(); } });
		InputComponent->KeyBindings.Add(Tb);
	}
	const FKey Digits[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero };
	for (int32 i = 0; i < 10; ++i)
	{
		FInputKeyBinding B(FInputChord(Digits[i]), IE_Pressed);
		B.KeyDelegate.GetDelegateForManualSet().BindWeakLambda(this, [this, i]() { TeleportTo(i); });
		InputComponent->KeyBindings.Add(B);
	}
}

void AGalliPlayerController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	if (InPawn && !IsVehicle(InPawn))
	{
		OnFootPawn = InPawn;
	}
	ApplyMappingContexts(InPawn);
	if (IsVehicle(InPawn)) { StartEngineAudio(InPawn); } else { StopEngineAudio(); }
}

// Engine loops synthesised by galli-prototype/tools/gen_audio.py (our own); "jeep" profile from scripts/sfx.gd:
// rendered at firing rate f0 = 34 Hz, idle 15 Hz, redline 72 Hz -> pitch = rate / f0.
static constexpr float EngF0 = 34.f, EngIdle = 15.f, EngTop = 72.f;

void AGalliPlayerController::StartEngineAudio(APawn* Car)
{
	StopEngineAudio();
	if (!SndEngOn) { SndEngOn = LoadObject<USoundBase>(nullptr, TEXT("/Game/Butwal/Audio/eng_jeep_on.eng_jeep_on")); }
	if (!SndEngOff) { SndEngOff = LoadObject<USoundBase>(nullptr, TEXT("/Game/Butwal/Audio/eng_jeep_off.eng_jeep_off")); }
	if (!SndEngOn || !SndEngOff || !Car) { return; }
	EngOn = UGameplayStatics::SpawnSoundAttached(SndEngOn, Car->GetRootComponent(), NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false, 0.f);
	EngOff = UGameplayStatics::SpawnSoundAttached(SndEngOff, Car->GetRootComponent(), NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false, 0.6f);
}

void AGalliPlayerController::StopEngineAudio()
{
	if (EngOn) { EngOn->Stop(); EngOn = nullptr; }
	if (EngOff) { EngOff->Stop(); EngOff = nullptr; }
}

void AGalliPlayerController::UpdateEngineAudio()
{
	APawn* P = GetPawn();
	if (!EngOn || !EngOff || !P) { return; }
	UChaosWheeledVehicleMovementComponent* M = P->FindComponentByClass<UChaosWheeledVehicleMovementComponent>();
	float Ratio = 0.f, Throttle = 0.f;
	if (M)
	{
		const float MaxRpm = FMath::Max(1.f, M->GetEngineMaxRotationSpeed());
		Ratio = FMath::Clamp(M->GetEngineRotationSpeed() / MaxRpm, 0.f, 1.f);
		Throttle = FMath::Clamp(M->GetThrottleInput(), 0.f, 1.f);
	}
	const float Pitch = (EngIdle + (EngTop - EngIdle) * Ratio) / EngF0;
	EngOn->SetPitchMultiplier(Pitch);
	EngOff->SetPitchMultiplier(Pitch);
	EngOn->SetVolumeMultiplier(0.15f + 0.85f * Throttle);
	EngOff->SetVolumeMultiplier(0.6f * (1.f - Throttle) + 0.1f);
}

void AGalliPlayerController::ToggleFly()
{
	if (FlyPawn && GetPawn() == FlyPawn)
	{
		APawn* Back = PreFlyPawn ? PreFlyPawn.Get() : OnFootPawn.Get();
		// Playtest 2026-10-14: land where fly mode is closed, not back where it started. Drop the character (or the car being
		// driven) onto the first solid surface under the fly camera: road/ground/roof, skipping trees, poles and parked props.
		FVector Ground;
		if (Back && RoadGroundAt(FlyPawn->GetActorLocation(), Ground))
		{
			const FRotator Yaw(0.f, GetControlRotation().Yaw, 0.f);
			if (ACharacter* Ch = Cast<ACharacter>(Back))
			{
				const float Half = Ch->GetCapsuleComponent() ? Ch->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 90.f;
				Ch->SetActorLocationAndRotation(Ground + FVector(0, 0, Half + 5.f), Yaw, false, nullptr, ETeleportType::TeleportPhysics);
				if (Ch->GetCharacterMovement()) { Ch->GetCharacterMovement()->Velocity = FVector::ZeroVector; }
			}
			else
			{
				Back->SetActorLocationAndRotation(Ground + FVector(0, 0, 150.f), Yaw, false, nullptr, ETeleportType::ResetPhysics);
				if (UPrimitiveComponent* Root = Cast<UPrimitiveComponent>(Back->GetRootComponent()))
				{
					Root->SetPhysicsLinearVelocity(FVector::ZeroVector);
					Root->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
				}
			}
		}
		if (Back) { Possess(Back); }
		FlyPawn->Destroy();
		FlyPawn = nullptr;
		Say(TEXT("Fly mode off"), 2.f);
		return;
	}
	APawn* Cur = GetPawn();
	if (!Cur) { return; }
	PreFlyPawn = Cur;
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	const FRotator View = GetControlRotation();
	FlyPawn = GetWorld()->SpawnActor<ASpectatorPawn>(ASpectatorPawn::StaticClass(), Cur->GetActorLocation() + FVector(0, 0, 3000.f), View, P);
	if (!FlyPawn) { return; }
	FlyPawn->SetActorEnableCollision(false);
	StopEngineAudio();
	Possess(FlyPawn);
	SetControlRotation(FRotator(-25.f, View.Yaw, 0.f));
	if (UEnhancedInputLocalPlayerSubsystem* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer())) { Sub->ClearAllMappings(); }
	Say(TEXT("Fly mode: WASD move, mouse look, E/Q up/down, Shift fast, V to land back"), 6.f);
}

void AGalliPlayerController::UpdateFly(float DeltaTime)
{
	if (!FlyPawn || GetPawn() != FlyPawn) { return; }
	float Mx = 0.f, My = 0.f;
	GetInputMouseDelta(Mx, My);
	FRotator R = GetControlRotation();
	R.Yaw += Mx * 0.6f;
	R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch + My * 0.6f), -89.f, 89.f);
	SetControlRotation(R);
	const FVector Fwd = R.Vector();
	const FVector Right = FRotationMatrix(FRotator(0.f, R.Yaw, 0.f)).GetScaledAxis(EAxis::Y);
	FVector Move = FVector::ZeroVector;
	if (IsInputKeyDown(EKeys::W)) { Move += Fwd; }
	if (IsInputKeyDown(EKeys::S)) { Move -= Fwd; }
	if (IsInputKeyDown(EKeys::D)) { Move += Right; }
	if (IsInputKeyDown(EKeys::A)) { Move -= Right; }
	if (IsInputKeyDown(EKeys::E)) { Move += FVector::UpVector; }
	if (IsInputKeyDown(EKeys::Q)) { Move -= FVector::UpVector; }
	const float Speed = IsInputKeyDown(EKeys::LeftShift) ? 15000.f : 2500.f; // cm/s: 150 m/s fast, 25 m/s normal
	if (!Move.IsNearlyZero())
	{
		FlyPawn->SetActorLocation(FlyPawn->GetActorLocation() + Move.GetSafeNormal() * Speed * DeltaTime, false, nullptr, ETeleportType::TeleportPhysics);
	}
	FlyPawn->SetActorRotation(R);
}

void AGalliPlayerController::Horn()
{
	if (!SndHorn) { SndHorn = LoadObject<USoundBase>(nullptr, TEXT("/Game/Butwal/Audio/horn_car.horn_car")); }
	if (SndHorn && GetPawn()) { UGameplayStatics::PlaySoundAtLocation(this, SndHorn, GetPawn()->GetActorLocation()); }
}

void AGalliPlayerController::ApplyMappingContexts(APawn* InPawn)
{
	UEnhancedInputLocalPlayerSubsystem* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer());
	if (!Sub)
	{
		return;
	}
	Sub->ClearAllMappings();
	const bool bCar = IsVehicle(InPawn);
	if (UInputMappingContext* A = bCar ? CarContext : FootContext) { Sub->AddMappingContext(A, 0); }
	if (UInputMappingContext* B = bCar ? CarLookContext : FootLookContext) { Sub->AddMappingContext(B, 0); }
}

bool AGalliPlayerController::IsVehicle(const APawn* InPawn) const
{
	return InPawn && !InPawn->IsA<ACharacter>() && !InPawn->IsA<ASpectatorPawn>();
}

void AGalliPlayerController::ToggleVehicle()
{
	APawn* Current = GetPawn();
	if (!Current)
	{
		return;
	}
	if (IsVehicle(Current))
	{
		// Get out on the driver's (right-hand, Nepal) side.
		const FVector Exit = Current->GetActorLocation() + Current->GetActorRightVector() * 250.f + FVector(0, 0, 120.f);
		if (OnFootPawn)
		{
			OnFootPawn->SetActorLocation(Exit, false, nullptr, ETeleportType::TeleportPhysics);
			OnFootPawn->SetActorHiddenInGame(false);
			OnFootPawn->SetActorEnableCollision(true);
			Possess(OnFootPawn);
		}
		return;
	}

	APawn* Best = nullptr;
	double BestDist = 800.0 * 800.0;
	for (TActorIterator<APawn> It(GetWorld()); It; ++It)
	{
		if (*It != Current && IsVehicle(*It))
		{
			const double D = FVector::DistSquared(It->GetActorLocation(), Current->GetActorLocation());
			if (D < BestDist) { BestDist = D; Best = *It; }
		}
	}
	// A parked street vehicle that is drivable: swap the static instance for a drivable pawn of the same model.
	UInstancedStaticMeshComponent* Ism = nullptr;
	int32 Inst = INDEX_NONE;
	FTransform Xf;
	double PDist = 0.0;
	const int32 Spec = FindParked(Current->GetActorLocation(), Best ? FMath::Sqrt(BestDist) : 600.0, Ism, Inst, Xf, PDist);
	if (Spec != INDEX_NONE && Ism)
	{
		const FTransform Origin(FRotator(0.f, Xf.Rotator().Yaw, 0.f), Xf.GetLocation());
		if (APawn* Car = AGalliVehicle::SpawnVehicle(GetWorld(), Spec, Origin))
		{
			if (!Ism->RemoveInstance(Inst))
			{
				// fallback: shrink the parked instance away (static ISM that refuses edits)
				FTransform Gone = Xf;
				Gone.SetScale3D(FVector(0.001f));
				Gone.AddToTranslation(FVector(0, 0, -5000.f));
				Ism->UpdateInstanceTransform(Inst, Gone, true, true, true);
			}
			Best = Car;
			UE_LOG(LogTemp, Display, TEXT("GALLIVEHICLE took parked %s"), *AGalliVehicle::GetSpecs()[Spec].Name);
		}
	}
	if (!Best)
	{
		Say(TEXT("No drivable vehicle within 6-8 m. Press C to bring one (Shift+C chooses which)."));
		return;
	}
	OnFootPawn = Current;
	Current->SetActorHiddenInGame(true);
	Current->SetActorEnableCollision(false);
	Possess(Best);
}

void AGalliPlayerController::SpawnCar()
{
	APawn* Current = GetPawn();
	if (!Current || !CarClass || IsVehicle(Current))
	{
		return;
	}
	const FVector Ahead = Current->GetActorLocation() + Current->GetActorForwardVector() * 600.f;
	FVector Ground;
	if (!RoadGroundAt(Ahead, Ground))
	{
		Ground = Ahead;
	}
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
	FRotator Yaw(0.f, Current->GetActorRotation().Yaw + 90.f, 0.f);
	{
		// Line the car up with the road there (nearest centreline within 20 m), pointing the way the player faces;
		// crosswise (old behaviour) only off-road. Road agent 2026-10-14: crosswise cars drove into the kerb.
		FGalliRoadHit Hit;
		if (FGalliRoads::Get().Nearest(Ground, 2000.f, nullptr, Hit))
		{
			const FVector D = FVector::DotProduct(Hit.Dir, Current->GetActorForwardVector()) >= 0.f ? Hit.Dir : -Hit.Dir;
			Yaw = FRotator(0.f, D.Rotation().Yaw, 0.f);
		}
	}
	const TArray<FGalliVehicleSpec>& Specs = AGalliVehicle::GetSpecs();
	if (CarChoice > 0 && Specs.IsValidIndex(CarChoice - 1))
	{
		if (AGalliVehicle::SpawnVehicle(GetWorld(), CarChoice - 1, FTransform(Yaw, Ground + FVector(0, 0, 20.f))))
		{
			Say(FString::Printf(TEXT("%s ready. Press F next to it to drive."), *Specs[CarChoice - 1].Display));
		}
		return;
	}
	if (GetWorld()->SpawnActor<APawn>(CarClass, Ground + FVector(0, 0, 80.f), Yaw, P))
	{
		Say(TEXT("Car ready. Press F next to it to drive."));
	}
}

void AGalliPlayerController::CycleCar()
{
	const TArray<FGalliVehicleSpec>& Specs = AGalliVehicle::GetSpecs();
	CarChoice = (CarChoice + 1) % (Specs.Num() + 1);
	const FString Name = CarChoice == 0 ? FString(TEXT("Offroad (UE template)")) : Specs[CarChoice - 1].Display;
	Say(FString::Printf(TEXT("C brings: %s  (%d/%d, Shift+C next)"), *Name, CarChoice + 1, Specs.Num() + 1), 3.f);
}

void AGalliPlayerController::CacheParkedComponents()
{
	bParkedCached = true;
	ParkedComponents.Reset();
	if (AGalliVehicle::GetSpecs().Num() == 0)
	{
		return;
	}
	static const FString Prefix = TEXT("/Game/Butwal/Street/");
	TMap<const UStaticMesh*, int32> MeshSpec;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> Comps(*It);
		for (UInstancedStaticMeshComponent* C : Comps)
		{
			const UStaticMesh* M = C ? C->GetStaticMesh() : nullptr;
			if (!M)
			{
				continue;
			}
			const int32* Found = MeshSpec.Find(M);
			if (!Found)
			{
				// /Game/Butwal/Street/<Name>/... -> street asset name
				const FString Path = M->GetPathName();
				int32 Spec = INDEX_NONE;
				if (Path.StartsWith(Prefix))
				{
					const FString Rest = Path.Mid(Prefix.Len());
					FString Name, Tail;
					if (!Rest.Split(TEXT("/"), &Name, &Tail))
					{
						Name = Rest;
					}
					Spec = AGalliVehicle::FindSpecForParkedMesh(Name);
				}
				Found = &MeshSpec.Add(M, Spec);
			}
			if (*Found != INDEX_NONE)
			{
				ParkedComponents.Add(TPair<TWeakObjectPtr<UInstancedStaticMeshComponent>, int32>(C, *Found));
			}
		}
	}
	UE_LOG(LogTemp, Display, TEXT("GALLIVEHICLE %d instanced component(s) hold drivable parked vehicles"), ParkedComponents.Num());
}

int32 AGalliPlayerController::FindParked(const FVector& At, double MaxDist, UInstancedStaticMeshComponent*& OutIsm, int32& OutInstance,
	FTransform& OutXf, double& OutDist, bool bCarsOnly)
{
	if (!bParkedCached)
	{
		CacheParkedComponents();
	}
	int32 BestSpec = INDEX_NONE;
	OutDist = MaxDist;
	for (const TPair<TWeakObjectPtr<UInstancedStaticMeshComponent>, int32>& P : ParkedComponents)
	{
		UInstancedStaticMeshComponent* C = P.Key.Get();
		if (bCarsOnly && AGalliVehicle::GetSpecs()[P.Value].bBike)
		{
			continue;
		}
		if (!C || FVector::Dist(C->Bounds.Origin, At) > C->Bounds.SphereRadius + MaxDist)
		{
			continue;
		}
		for (const int32 I : C->GetInstancesOverlappingSphere(At, (float)MaxDist, true))
		{
			FTransform T;
			if (!C->GetInstanceTransform(I, T, true))
			{
				continue;
			}
			const double D = FVector::Dist2D(T.GetLocation(), At);
			if (D < OutDist)
			{
				OutDist = D;
				BestSpec = P.Value;
				OutIsm = C;
				OutInstance = I;
				OutXf = T;
			}
		}
	}
	return BestSpec;
}

bool AGalliPlayerController::GroundAt(const FVector& XY, FVector& OutGround) const
{
	FHitResult Hit;
	const FVector Start(XY.X, XY.Y, 300000.0);
	const FVector End(XY.X, XY.Y, -10000.0);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(GalliGround), false, GetPawn());
	if (GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Q))
	{
		OutGround = Hit.ImpactPoint;
		return true;
	}
	return false;
}

void AGalliPlayerController::TeleportTo(int32 Index)
{
	APawn* P = GetPawn();
	if (!P || !Places.IsValidIndex(Index))
	{
		return;
	}
	CurrentPlace = Index;
	const FGalliTeleport& T = Places[Index];
	FVector Ground = T.Location;
	{
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(GalliGround), false, P);
		if (GetWorld()->LineTraceSingleByChannel(Hit, FVector(T.Location.X, T.Location.Y, 300000.0), FVector(T.Location.X, T.Location.Y, -10000.0), ECC_Visibility, Q))
		{
			Ground = Hit.ImpactPoint;
			UE_LOG(LogTemp, Display, TEXT("GALLITELEPORT %s: landed on %s at z=%.2f m (data z=%.2f m)"), *T.Name,
				Hit.GetActor() ? *Hit.GetActor()->GetName() : TEXT("?"), Ground.Z / 100.0, T.Location.Z / 100.0);
		}
	}
	const float Up = P->IsA<ASpectatorPawn>() ? 3000.f : (IsVehicle(P) ? 150.f : 120.f);  // fly mode: arrive 30 m above
	P->SetActorLocation(Ground + FVector(0, 0, Up), false, nullptr, ETeleportType::ResetPhysics);
	Say(FString::Printf(TEXT("%d. %s"), Index + 1, *T.Name), 5.f);
}

void AGalliPlayerController::NextPlace()
{
	if (Places.Num() > 0) { TeleportTo((CurrentPlace + 1) % Places.Num()); }
}

void AGalliPlayerController::PrevPlace()
{
	if (Places.Num() > 0) { TeleportTo((CurrentPlace - 1 + Places.Num()) % Places.Num()); }
}

void AGalliPlayerController::ShowHelp()
{
	FString Msg = TEXT("Galli Butwal demo | WASD move, mouse look, Space jump | F get in/out (parked cars/bikes too), C bring car, Shift+C choose car, G horn, V fly, M map zoom, X map on/off | T/Shift+T next/prev place | H help\n");
	for (int32 i = 0; i < Places.Num() && i < 10; ++i)
	{
		Msg += FString::Printf(TEXT("%d %s   "), (i + 1) % 10, *Places[i].Name);
	}
	Say(Msg, 12.f);
}

void AGalliPlayerController::LoadTeleports()
{
	Places.Reset();
	if (FParse::Param(FCommandLine::Get(), TEXT("GalliPublicReview")))
	{
		UE_LOG(LogTemp, Display, TEXT("GALLIPUBLICREVIEW private place loading bypassed"));
		return;
	}
	FString Text;
	const FString Path = FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/teleports.json"));
	if (!FFileHelper::LoadFileToString(Text, *Path))
	{
		return;
	}
	TArray<TSharedPtr<FJsonValue>> Arr;
	const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
	if (!FJsonSerializer::Deserialize(Reader, Arr))
	{
		return;
	}
	for (const TSharedPtr<FJsonValue>& V : Arr)
	{
		const TSharedPtr<FJsonObject> O = V->AsObject();
		const TArray<TSharedPtr<FJsonValue>>& L = O->GetArrayField(TEXT("ue_cm"));
		FGalliTeleport T;
		T.Name = O->GetStringField(TEXT("name"));
		T.Location = FVector(L[0]->AsNumber(), L[1]->AsNumber(), L[2]->AsNumber());
		double Yaw = 0.0;
		if (O->TryGetNumberField(TEXT("yaw"), Yaw))
		{
			T.Yaw = (float)Yaw;
		}
		Places.Add(T);
	}
}

void AGalliPlayerController::Say(const FString& Msg, float Seconds) const
{
	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(-1, Seconds, FColor::White, Msg);
	}
}
