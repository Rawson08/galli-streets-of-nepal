#include "GalliVehicle.h"

#include "Camera/CameraComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InputComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/ConstructorHelpers.h"
#include "Chaos/ChaosEngineInterface.h"
#include "Chaos/PBDSuspensionConstraintData.h"
#include "Physics/PhysicsInterfaceCore.h"

DEFINE_LOG_CATEGORY_STATIC(LogGalliVehicle, Log, All);

// ---- wheel classes ---------------------------------------------------------------------------------------------------
// Chaos reads wheel parameters from the wheel class CDO; radius and position are per vehicle (SetWheelRadius,
// AdditionalOffset). Springs: Chaos rests the car at the wheel-centre height whatever the mass (resting force from the
// sprung mass), so SpringRate only sets stiffness.
static void GalliWheelDefaults(UChaosVehicleWheel* W, bool bFront, bool bBike)
{
	W->AxleType = bFront ? EAxleType::Front : EAxleType::Rear;
	W->WheelRadius = bBike ? 30.f : 32.f;
	W->WheelWidth = bBike ? 10.f : 20.f;
	W->WheelMass = bBike ? 8.f : 20.f;
	W->CorneringStiffness = bBike ? 700.f : 1000.f;
	W->FrictionForceMultiplier = 3.f;
	W->SideSlipModifier = 1.f;
	W->SlipThreshold = 20.f;
	W->SkidThreshold = 20.f;
	W->bAffectedBySteering = bFront;
	W->MaxSteerAngle = bFront ? (bBike ? 32.f : 38.f) : 0.f;
	W->bAffectedByBrake = true;
	W->bAffectedByHandbrake = !bFront;
	W->bAffectedByEngine = true; // the differential split decides which axle is driven
	W->bABSEnabled = false;
	W->bTractionControlEnabled = false;
	W->MaxBrakeTorque = bBike ? 600.f : 1600.f;
	W->MaxHandBrakeTorque = bBike ? 800.f : 3000.f;
	W->SuspensionMaxRaise = bBike ? 8.f : 10.f;
	W->SuspensionMaxDrop = bBike ? 8.f : 10.f;
	W->SuspensionDampingRatio = 0.5f;
	W->WheelLoadRatio = 0.5f;
	W->SpringRate = bBike ? 120.f : 250.f;
	W->SpringPreload = 50.f;
	W->RollbarScaling = bBike ? 0.6f : 0.15f;
	W->SweepShape = ESweepShape::Spherecast; // kerbs and speed breakers
	W->SweepType = ESweepType::SimpleSweep;
	W->Offset = FVector::ZeroVector;
}

UGalliWheelFront::UGalliWheelFront(const FObjectInitializer& OI) : Super(OI) { GalliWheelDefaults(this, true, false); }
UGalliWheelRear::UGalliWheelRear(const FObjectInitializer& OI) : Super(OI) { GalliWheelDefaults(this, false, false); }
UGalliBikeWheelFront::UGalliBikeWheelFront(const FObjectInitializer& OI) : Super(OI) { GalliWheelDefaults(this, true, true); }
UGalliBikeWheelRear::UGalliBikeWheelRear(const FObjectInitializer& OI) : Super(OI) { GalliWheelDefaults(this, false, true); }

// ---- movement: suspension constraints on a non-skeletal body -------------------------------------------------------------
void UGalliVehicleMovement::FixupSkeletalMesh()
{
	Super::FixupSkeletalMesh();
	if (GetSkeletalMesh() || !UpdatedPrimitive || !VehicleSimulationPT)
	{
		return;  // skeletal vehicles: stock path
	}
	FBodyInstance* TargetInstance = UpdatedPrimitive->GetBodyInstance();
	if (!TargetInstance)
	{
		return;
	}
	GalliConstraints.Reset();
	for (int32 WheelIdx = 0; WheelIdx < WheelSetups.Num() && WheelIdx < Wheels.Num(); ++WheelIdx)
	{
		FChaosWheelSetup& WheelSetup = WheelSetups[WheelIdx];
		UChaosVehicleWheel* Wheel = Wheels[WheelIdx];
		if (!Wheel)
		{
			continue;
		}
		// same constraint setup as UChaosWheeledVehicleMovementComponent::FixupSkeletalMesh
		FPhysicsCommand::ExecuteWrite(TargetInstance->GetPhysicsActor(), [&](const FPhysicsActorHandle& Chassis)
		{
			const FVector LocalWheel = GetWheelRestingPosition(WheelSetup);
			FPhysicsConstraintHandle ConstraintHandle = FPhysicsInterface::CreateSuspension(Chassis, LocalWheel);
			if (ConstraintHandle.IsValid())
			{
				GalliConstraints.Add(ConstraintHandle);
				if (Chaos::FSuspensionConstraint* Constraint = static_cast<Chaos::FSuspensionConstraint*>(ConstraintHandle.Constraint))
				{
					Constraint->SetHardstopStiffness(1.0f);
					Constraint->SetSpringStiffness(Chaos::MToCm(Wheel->SpringRate) * 0.25f);
					Constraint->SetSpringPreload(Chaos::MToCm(Wheel->SpringPreload));
					Constraint->SetSpringDamping(Wheel->SuspensionDampingRatio * 5.0f);
					Constraint->SetMinLength(-Wheel->SuspensionMaxRaise);
					Constraint->SetMaxLength(Wheel->SuspensionMaxDrop);
					Constraint->SetAxis(-Wheel->SuspensionAxis);
				}
			}
		});
	}
	VehicleSimulationPT->UpdateConstraintHandles(GalliConstraints);
}

FString UGalliVehicleMovement::DebugState()
{
	FBodyInstance* B = GetBodyInstance();
	return FString::Printf(TEXT("thrF=%.2f brkF=%.2f tgtGear=%d sleep=%d awake=%d sim=%d inair=%d onground=%d mass=%.0f pvo=%d cons=%d ctrl=%d"),
		ThrottleInput, BrakeInput, GetTargetGear(), VehicleState.bSleeping ? 1 : 0, B && B->IsInstanceAwake() ? 1 : 0,
		B && B->IsInstanceSimulatingPhysics() ? 1 : 0, VehicleState.bVehicleInAir ? 1 : 0, VehicleState.NumWheelsOnGround,
		B ? B->GetBodyMass() : -1.f, PVehicleOutput.IsValid() ? 1 : 0, GalliConstraints.Num(), GetController() ? 1 : 0);
}

void UGalliVehicleMovement::OnDestroyPhysicsState()
{
	for (FPhysicsConstraintHandle& H : GalliConstraints)
	{
		FPhysicsCommand::ExecuteWrite(H, [&](const FPhysicsConstraintHandle& C) { FPhysicsInterface::ReleaseConstraint(H); });
	}
	GalliConstraints.Empty();
	Super::OnDestroyPhysicsState();
}

// ---- specs -----------------------------------------------------------------------------------------------------------
static FVector JsonVec(const TSharedPtr<FJsonObject>& O, const TCHAR* Field)
{
	const TArray<TSharedPtr<FJsonValue>>* A = nullptr;
	if (O->TryGetArrayField(Field, A) && A->Num() >= 3)
	{
		return FVector((*A)[0]->AsNumber(), (*A)[1]->AsNumber(), (*A)[2]->AsNumber());
	}
	return FVector::ZeroVector;
}

const TArray<FGalliVehicleSpec>& AGalliVehicle::GetSpecs(bool bReload)
{
	static TArray<FGalliVehicleSpec> Specs;
	static bool bLoaded = false;
	if (bLoaded && !bReload)
	{
		return Specs;
	}
	bLoaded = true;
	Specs.Reset();
	bool bPersonal = true; // personal build default (Data/vehicles_config.json)
	FString Text;
	if (FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/vehicles_config.json"))))
	{
		TSharedPtr<FJsonObject> C;
		if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), C) && C)
		{
			C->TryGetBoolField(TEXT("include_personal"), bPersonal);
		}
	}
	if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/vehicles_drivable.json"))))
	{
		UE_LOG(LogGalliVehicle, Warning, TEXT("Data/vehicles_drivable.json not found: only the template car is drivable"));
		return Specs;
	}
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root)
	{
		UE_LOG(LogGalliVehicle, Error, TEXT("Data/vehicles_drivable.json: parse error"));
		return Specs;
	}
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("vehicles")))
	{
		const TSharedPtr<FJsonObject> O = V->AsObject();
		FGalliVehicleSpec S;
		S.Name = O->GetStringField(TEXT("name"));
		S.Display = O->GetStringField(TEXT("display"));
		S.bBike = O->GetStringField(TEXT("type")) == TEXT("bike");
		O->TryGetBoolField(TEXT("personal_use"), S.bPersonalUse);
		O->TryGetStringField(TEXT("body_mesh"), S.BodyMesh);
		if (S.bPersonalUse && !bPersonal)
		{
			continue;
		}
		if (S.BodyMesh.IsEmpty())
		{
			UE_LOG(LogGalliVehicle, Warning, TEXT("%s: no body_mesh yet (run Tools/ue_import_vehicles.py) - skipped"), *S.Name);
			continue;
		}
		const TSharedPtr<FJsonObject> Box = O->GetObjectField(TEXT("body_box_cm"));
		S.BodyBox = FBox(JsonVec(Box, TEXT("min")), JsonVec(Box, TEXT("max")));
		S.MassKg = O->GetNumberField(TEXT("mass_kg"));
		S.TorqueNm = O->GetNumberField(TEXT("torque_nm"));
		S.MaxRpm = O->GetNumberField(TEXT("max_rpm"));
		S.Drive = O->GetStringField(TEXT("drive"));
		for (const TSharedPtr<FJsonValue>& W : O->GetArrayField(TEXT("physics_wheels")))
		{
			const TSharedPtr<FJsonObject> WO = W->AsObject();
			FGalliPhysWheel P;
			P.Pos = JsonVec(WO, TEXT("pos_cm"));
			P.Radius = WO->GetNumberField(TEXT("radius_cm"));
			P.Width = WO->GetNumberField(TEXT("width_cm"));
			P.bFront = WO->GetBoolField(TEXT("front"));
			S.PhysWheels.Add(P);
		}
		for (const TSharedPtr<FJsonValue>& W : O->GetArrayField(TEXT("visual_wheels")))
		{
			const TSharedPtr<FJsonObject> WO = W->AsObject();
			FGalliVisualWheel VW;
			VW.Name = WO->GetStringField(TEXT("name"));
			WO->TryGetStringField(TEXT("mesh"), VW.Mesh);
			VW.Pos = JsonVec(WO, TEXT("pos_cm"));
			VW.Radius = WO->GetNumberField(TEXT("radius_cm"));
			VW.PhysIndex = (int32)WO->GetNumberField(TEXT("phys"));
			S.VisualWheels.Add(VW);
		}
		for (const TSharedPtr<FJsonValue>& P : O->GetArrayField(TEXT("parked_meshes")))
		{
			S.ParkedMeshes.Add(P->AsString());
		}
		if (S.PhysWheels.Num() != 4)
		{
			UE_LOG(LogGalliVehicle, Warning, TEXT("%s: expected 4 physics wheels, got %d - skipped"), *S.Name, S.PhysWheels.Num());
			continue;
		}
		Specs.Add(MoveTemp(S));
	}
	UE_LOG(LogGalliVehicle, Display, TEXT("GALLIVEHICLES %d drivable vehicle(s) (include_personal=%d)"), Specs.Num(), bPersonal ? 1 : 0);
	return Specs;
}

int32 AGalliVehicle::FindSpecForParkedMesh(const FString& StreetAssetName)
{
	const TArray<FGalliVehicleSpec>& Specs = GetSpecs();
	for (int32 i = 0; i < Specs.Num(); ++i)
	{
		if (Specs[i].ParkedMeshes.Contains(StreetAssetName))
		{
			return i;
		}
	}
	return INDEX_NONE;
}

AGalliVehicle* AGalliVehicle::SpawnVehicle(UWorld* World, int32 Index, const FTransform& ModelOrigin)
{
	const TArray<FGalliVehicleSpec>& Specs = GetSpecs();
	if (!World || !Specs.IsValidIndex(Index))
	{
		return nullptr;
	}
	const FGalliVehicleSpec& S = Specs[Index];
	const FVector Bmin = S.BodyBox.Min, Bmax = S.BodyBox.Max;
	// Chassis box = actor origin; same rules as ApplySpec
	float WheelZ = 0.f;
	for (const FGalliPhysWheel& W : S.PhysWheels) { WheelZ += W.Pos.Z / S.PhysWheels.Num(); }
	const float Bottom = FMath::Max(Bmin.Z, WheelZ), Top = FMath::Max(Bottom + 30.f, Bmax.Z * (S.bBike ? 0.85f : 0.92f));
	const FVector Centre((Bmin.X + Bmax.X) * 0.5f, 0.f, (Bottom + Top) * 0.5f);
	FTransform T = ModelOrigin;
	T.SetLocation(ModelOrigin.TransformPosition(Centre) + FVector(0, 0, 8.f)); // drop in from 8 cm
	T.SetScale3D(FVector::OneVector);
	AGalliVehicle* V = World->SpawnActorDeferred<AGalliVehicle>(AGalliVehicle::StaticClass(), T, nullptr, nullptr,
		ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!V)
	{
		return nullptr;
	}
	V->SpecIndex = Index;
	V->FinishSpawning(T);
	return V;
}

// ---- actor -----------------------------------------------------------------------------------------------------------
AGalliVehicle::AGalliVehicle()
{
	PrimaryActorTick.bCanEverTick = true;
	Chassis = CreateDefaultSubobject<UBoxComponent>(TEXT("Chassis"));
	Chassis->SetBoxExtent(FVector(180.f, 80.f, 50.f));
	Chassis->SetCollisionProfileName(UCollisionProfile::Vehicle_ProfileName);
	Chassis->SetSimulatePhysics(true);
	Chassis->SetHiddenInGame(true);
	Chassis->BodyInstance.bUseCCD = true;
	Chassis->BodyInstance.bNotifyRigidBodyCollision = true;  // OnActorHit (drive-test hit log, crash sounds later)
	SetRootComponent(Chassis);

	LeanRoot = CreateDefaultSubobject<USceneComponent>(TEXT("LeanRoot"));
	LeanRoot->SetupAttachment(Chassis);
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(LeanRoot);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Body->SetGenerateOverlapEvents(false);

	Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
	Arm->SetupAttachment(Chassis);
	Arm->TargetArmLength = 600.f;
	Arm->SocketOffset = FVector(0, 0, 140.f);
	Arm->SetRelativeRotation(FRotator(-8.f, 0.f, 0.f));
	Arm->bUsePawnControlRotation = false;
	Arm->bInheritPitch = false;
	Arm->bInheritRoll = false;
	Arm->bEnableCameraLag = true;
	Arm->bEnableCameraRotationLag = true;
	Arm->CameraLagSpeed = 8.f;
	Arm->CameraRotationLagSpeed = 6.f;
	Arm->bDoCollisionTest = true;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Arm);
	Camera->FieldOfView = 80.f;

	Movement = CreateDefaultSubobject<UGalliVehicleMovement>(TEXT("VehicleMovement"));
	Movement->WheelSetups.SetNum(4);
	for (int32 i = 0; i < 4; ++i)
	{
		Movement->WheelSetups[i].WheelClass = i < 2 ? UGalliWheelFront::StaticClass() : UGalliWheelRear::StaticClass();
		Movement->WheelSetups[i].BoneName = FName(*FString::Printf(TEXT("GalliWheel%d"), i)); // must be set (CanCreateVehicle); ignored without a skinned mesh
		Movement->WheelSetups[i].AdditionalOffset = FVector(i < 2 ? 130.f : -130.f, (i % 2) ? 75.f : -75.f, -20.f);
	}
	Movement->bReverseAsBrake = true;
	// A torque curve must exist when the component first registers: Chaos switches the mechanical simulation (engine,
	// gearbox) off for good on a vehicle created with an empty curve (vehicle test 20261014: every car 0 km/h).
	if (FRichCurve* C = Movement->EngineSetup.TorqueCurve.GetRichCurve())
	{
		C->AddKey(0.f, 0.6f);
		C->AddKey(3000.f, 1.0f);
		C->AddKey(6000.f, 0.8f);
	}

	static ConstructorHelpers::FObjectFinder<UInputAction> Thr(TEXT("/Game/VehicleTemplate/Input/Actions/IA_Throttle"));
	static ConstructorHelpers::FObjectFinder<UInputAction> Brk(TEXT("/Game/VehicleTemplate/Input/Actions/IA_Brake"));
	static ConstructorHelpers::FObjectFinder<UInputAction> Str(TEXT("/Game/VehicleTemplate/Input/Actions/IA_Steering"));
	static ConstructorHelpers::FObjectFinder<UInputAction> Hbk(TEXT("/Game/VehicleTemplate/Input/Actions/IA_Handbrake"));
	static ConstructorHelpers::FObjectFinder<UInputAction> Lk(TEXT("/Game/VehicleTemplate/Input/Actions/IA_LookAround"));
	static ConstructorHelpers::FObjectFinder<UInputAction> Rst(TEXT("/Game/VehicleTemplate/Input/Actions/IA_Reset"));
	static ConstructorHelpers::FObjectFinder<UInputAction> Cam(TEXT("/Game/VehicleTemplate/Input/Actions/IA_ToggleCamera"));
	IAThrottle = Thr.Object;
	IABrake = Brk.Object;
	IASteering = Str.Object;
	IAHandbrake = Hbk.Object;
	IALook = Lk.Object;
	IAReset = Rst.Object;
	IAToggleCamera = Cam.Object;
}

void AGalliVehicle::BeginPlay()
{
	Super::BeginPlay();
	ApplySpec();
}

void AGalliVehicle::ApplySpec()
{
	const TArray<FGalliVehicleSpec>& Specs = GetSpecs();
	if (!Specs.IsValidIndex(SpecIndex))
	{
		return;
	}
	const FGalliVehicleSpec& S = Specs[SpecIndex];
	// Chassis box: from the wheel-centre height to just under the roof line, between the wheels sideways (mirrors excluded).
	float WheelZ = 0.f, HalfTrack = 0.f, WheelW = 0.f;
	for (const FGalliPhysWheel& W : S.PhysWheels)
	{
		WheelZ += W.Pos.Z / S.PhysWheels.Num();
		HalfTrack = FMath::Max(HalfTrack, FMath::Abs(W.Pos.Y));
		WheelW = FMath::Max(WheelW, W.Width);
	}
	const FVector Bmin = S.BodyBox.Min, Bmax = S.BodyBox.Max;
	const float Bottom = FMath::Max(Bmin.Z, WheelZ), Top = FMath::Max(Bottom + 30.f, Bmax.Z * (S.bBike ? 0.85f : 0.92f));
	BoxCentre = FVector((Bmin.X + Bmax.X) * 0.5f, 0.f, (Bottom + Top) * 0.5f);
	const float HalfW = S.bBike ? 25.f : FMath::Min((Bmax.Y - Bmin.Y) * 0.5f, HalfTrack + WheelW * 0.5f);
	Chassis->SetBoxExtent(FVector((Bmax.X - Bmin.X) * 0.48f, HalfW, (Top - Bottom) * 0.5f));
	LeanRoot->SetRelativeLocation(-BoxCentre);

	if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *S.BodyMesh))
	{
		Body->SetStaticMesh(M);
	}
	else
	{
		UE_LOG(LogGalliVehicle, Error, TEXT("%s: body mesh %s not found"), *S.Name, *S.BodyMesh);
	}
	for (UStaticMeshComponent* C : WheelMeshes)
	{
		if (C) { C->DestroyComponent(); }
	}
	WheelMeshes.Reset();
	for (const FGalliVisualWheel& VW : S.VisualWheels)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, *FString::Printf(TEXT("Wheel_%s"), *VW.Name));
		C->SetupAttachment(LeanRoot);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetRelativeLocation(VW.Pos);
		C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *VW.Mesh));
		C->RegisterComponent();
		WheelMeshes.Add(C);
	}

	Movement->Mass = S.MassKg;
	Movement->bEnableCenterOfMassOverride = true;
	// low centre of mass (wheel-centre height; bikes lower still) keeps the narrow stabiliser track upright
	Movement->CenterOfMassOverride = FVector(0.f, 0.f, WheelZ - BoxCentre.Z - (S.bBike ? 15.f : 0.f));
	Movement->ChassisHeight = Top - Bottom;
	Movement->ChassisWidth = HalfW * 2.f;
	Movement->DragCoefficient = S.bBike ? 0.6f : 0.3f;
	Movement->EngineSetup.MaxTorque = S.TorqueNm;
	Movement->EngineSetup.MaxRPM = S.MaxRpm;
	Movement->EngineSetup.EngineIdleRPM = S.bBike ? 1400.f : 900.f;
	FRichCurve* Curve = Movement->EngineSetup.TorqueCurve.GetRichCurve();
	Curve->Reset();
	Curve->AddKey(0.f, 0.55f);
	Curve->AddKey(S.MaxRpm * 0.25f, 0.85f);
	Curve->AddKey(S.MaxRpm * 0.6f, 1.0f);
	Curve->AddKey(S.MaxRpm, 0.8f);
	Movement->DifferentialSetup.DifferentialType = EVehicleDifferential::AllWheelDrive;
	Movement->DifferentialSetup.FrontRearSplit = S.Drive == TEXT("fwd") ? 0.f : S.Drive == TEXT("rwd") ? 1.f : 0.5f;
	Movement->TransmissionSetup.bUseAutomaticGears = true;
	for (int32 i = 0; i < 4; ++i)
	{
		const FGalliPhysWheel& W = S.PhysWheels[i];
		FChaosWheelSetup& WS = Movement->WheelSetups[i];
		WS.WheelClass = S.bBike ? (W.bFront ? UGalliBikeWheelFront::StaticClass() : UGalliBikeWheelRear::StaticClass())
			: (W.bFront ? UGalliWheelFront::StaticClass() : UGalliWheelRear::StaticClass());
		WS.BoneName = FName(*FString::Printf(TEXT("GalliWheel%d"), i)); // non-None required; no skinned mesh -> offset only
		WS.AdditionalOffset = W.Pos - BoxCentre;
	}
	Movement->EnableMechanicalSim(true);
	// Rebuild the Chaos vehicle with the new wheels / engine / mass (physics state was created at registration).
	Movement->RecreatePhysicsState();
	for (int32 i = 0; i < 4; ++i)
	{
		Movement->SetWheelRadius(i, S.PhysWheels[i].Radius);
	}
	ChaseLength = FMath::Clamp((Bmax.X - Bmin.X) * 1.1f + 150.f, 350.f, 1500.f);
	Arm->TargetArmLength = ChaseLength;
	Arm->SocketOffset = FVector(0, 0, FMath::Clamp(Top * 0.9f, 110.f, 380.f));
	UE_LOG(LogGalliVehicle, Display, TEXT("GALLIVEHICLE spawned %s: box %s cm, mass %.0f kg, %d visual wheels"), *S.Name,
		*Chassis->GetScaledBoxExtent().ToString(), S.MassKg, WheelMeshes.Num());
}

void AGalliVehicle::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	// Chaos wakes a vehicle on input only for skeletal-mesh bodies (WakeAllEnabledRigidBodies); a resting box chassis
	// stays asleep and ignores engine / tyre forces (vehicle test 20261014: 0 km/h at full throttle). Wake it here.
	if (Movement && Chassis && !Chassis->RigidBodyIsAwake() &&
		(FMath::Abs(Movement->GetThrottleInput()) > 0.01f || FMath::Abs(Movement->GetBrakeInput()) > 0.01f ||
		 FMath::Abs(Movement->GetSteeringInput()) > 0.01f))
	{
		Chassis->WakeAllRigidBodies();
	}
	UpdateVisuals(DeltaSeconds);
}

void AGalliVehicle::UpdateVisuals(float DeltaSeconds)
{
	const TArray<FGalliVehicleSpec>& Specs = GetSpecs();
	if (!Specs.IsValidIndex(SpecIndex))
	{
		return;
	}
	const FGalliVehicleSpec& S = Specs[SpecIndex];
	for (int32 i = 0; i < WheelMeshes.Num() && i < S.VisualWheels.Num(); ++i)
	{
		const FGalliVisualWheel& VW = S.VisualWheels[i];
		if (!WheelMeshes[i] || !Movement->Wheels.IsValidIndex(VW.PhysIndex) || !Movement->Wheels[VW.PhysIndex])
		{
			continue;
		}
		const UChaosVehicleWheel* W = Movement->Wheels[VW.PhysIndex];
		// same convention as the template's VehicleAnimationInstance / WheelController
		WheelMeshes[i]->SetRelativeLocationAndRotation(VW.Pos - W->GetSuspensionAxis() * W->GetSuspensionOffset(),
			FRotator(W->GetRotationAngle(), W->GetSteerAngle(), 0.f));
	}
	if (S.bBike)
	{
		// visual lean into the turn: roll ~ atan(v^2 / (g R)), approximated from speed x steering, max 30 deg
		const float Speed = Movement->GetForwardSpeed(); // cm/s
		const float Steer = Movement->Wheels.Num() > 0 && Movement->Wheels[0] ? Movement->Wheels[0]->GetSteerAngle() : 0.f;
		const float Target = FMath::Clamp(-Steer * FMath::Clamp(Speed / 1500.f, 0.f, 1.2f), -30.f, 30.f);
		Lean = FMath::FInterpTo(Lean, Target, DeltaSeconds, 4.f);
		// lean about the ground contact line: rotate LeanRoot about the box-centre-relative ground point
		const FQuat Q(FVector::ForwardVector, FMath::DegreesToRadians(Lean));
		const FVector Pivot(0.f, 0.f, -BoxCentre.Z); // ground under the bike, in chassis space
		LeanRoot->SetRelativeLocationAndRotation(Pivot + Q.RotateVector(-BoxCentre - Pivot), Q);
	}
	if (!bHoodCamera && FPlatformTime::Seconds() - LastLookTime > 1.5)
	{
		LookYaw = FMath::FInterpTo(LookYaw, 0.f, DeltaSeconds, 3.f);
	}
	Arm->SetRelativeRotation(FRotator(bHoodCamera ? 0.f : -8.f, LookYaw, 0.f));
}

void AGalliVehicle::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	UEnhancedInputComponent* E = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!E)
	{
		UE_LOG(LogGalliVehicle, Error, TEXT("AGalliVehicle needs an EnhancedInputComponent"));
		return;
	}
	if (IAThrottle)
	{
		E->BindAction(IAThrottle, ETriggerEvent::Triggered, this, &AGalliVehicle::OnThrottle);
		E->BindAction(IAThrottle, ETriggerEvent::Completed, this, &AGalliVehicle::OnThrottleEnd);
	}
	if (IABrake)
	{
		E->BindAction(IABrake, ETriggerEvent::Triggered, this, &AGalliVehicle::OnBrake);
		E->BindAction(IABrake, ETriggerEvent::Completed, this, &AGalliVehicle::OnBrakeEnd);
	}
	if (IASteering)
	{
		E->BindAction(IASteering, ETriggerEvent::Triggered, this, &AGalliVehicle::OnSteer);
		E->BindAction(IASteering, ETriggerEvent::Completed, this, &AGalliVehicle::OnSteerEnd);
	}
	if (IAHandbrake)
	{
		E->BindAction(IAHandbrake, ETriggerEvent::Started, this, &AGalliVehicle::OnHandbrake);
		E->BindAction(IAHandbrake, ETriggerEvent::Completed, this, &AGalliVehicle::OnHandbrakeEnd);
	}
	if (IALook)
	{
		E->BindAction(IALook, ETriggerEvent::Triggered, this, &AGalliVehicle::OnLook);
	}
	if (IAReset)
	{
		E->BindAction(IAReset, ETriggerEvent::Started, this, &AGalliVehicle::OnResetVehicle);
	}
	if (IAToggleCamera)
	{
		E->BindAction(IAToggleCamera, ETriggerEvent::Started, this, &AGalliVehicle::OnToggleCamera);
	}
}

void AGalliVehicle::OnThrottle(const FInputActionValue& V) { Movement->SetThrottleInput(V.Get<FVector2D>().X); }
void AGalliVehicle::OnThrottleEnd(const FInputActionValue& V) { Movement->SetThrottleInput(0.f); }
void AGalliVehicle::OnBrake(const FInputActionValue& V) { Movement->SetBrakeInput(V.Get<FVector2D>().X); }
void AGalliVehicle::OnBrakeEnd(const FInputActionValue& V) { Movement->SetBrakeInput(0.f); }
void AGalliVehicle::OnSteer(const FInputActionValue& V) { Movement->SetSteeringInput(V.Get<FVector2D>().X); }
void AGalliVehicle::OnSteerEnd(const FInputActionValue& V) { Movement->SetSteeringInput(0.f); }
void AGalliVehicle::OnHandbrake(const FInputActionValue& V) { Movement->SetHandbrakeInput(true); }
void AGalliVehicle::OnHandbrakeEnd(const FInputActionValue& V) { Movement->SetHandbrakeInput(false); }

void AGalliVehicle::OnLook(const FInputActionValue& V)
{
	LookYaw = FMath::Clamp(LookYaw + V.Get<FVector2D>().X * 2.f, -170.f, 170.f);
	LastLookTime = FPlatformTime::Seconds();
}

void AGalliVehicle::OnResetVehicle(const FInputActionValue& V)
{
	// back on the wheels where it stands, facing the same way
	const FRotator R(0.f, GetActorRotation().Yaw, 0.f);
	SetActorLocationAndRotation(GetActorLocation() + FVector(0, 0, 60.f), R, false, nullptr, ETeleportType::TeleportPhysics);
	Chassis->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Chassis->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
}

void AGalliVehicle::OnToggleCamera(const FInputActionValue& V)
{
	bHoodCamera = !bHoodCamera;
	const TArray<FGalliVehicleSpec>& Specs = GetSpecs();
	const float Top = Specs.IsValidIndex(SpecIndex) ? Specs[SpecIndex].BodyBox.Max.Z : 150.f;
	Arm->TargetArmLength = bHoodCamera ? 0.f : ChaseLength;
	Arm->bEnableCameraLag = !bHoodCamera;
	// driver's eye: a little behind the middle, right-hand drive (Nepal), just under the roof
	Arm->SocketOffset = bHoodCamera ? FVector(-20.f, 35.f, Top * 0.8f - BoxCentre.Z) : FVector(0, 0, FMath::Clamp(Top * 0.9f, 110.f, 380.f));
	LookYaw = 0.f;
}
