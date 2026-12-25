#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "ChaosVehicleWheel.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "GalliVehicle.generated.h"

class UBoxComponent;
class UStaticMeshComponent;
class USpringArmComponent;
class UCameraComponent;
class UChaosWheeledVehicleMovementComponent;
class UInputAction;
struct FInputActionValue;

/** One rendered wheel: spun / steered / sprung from Chaos wheel PhysIndex. Positions are UE cm in the model frame. */
struct FGalliVisualWheel
{
	FString Name;
	FString Mesh;
	FVector Pos = FVector::ZeroVector;
	float Radius = 30.f;
	int32 PhysIndex = 0;
};

/** One Chaos wheel (cars: the four road wheels; bikes: four hidden stabiliser wheels beside the two real ones). */
struct FGalliPhysWheel
{
	FVector Pos = FVector::ZeroVector;
	float Radius = 30.f;
	float Width = 20.f;
	bool bFront = true;
};

/** A drivable vehicle from Data/vehicles_drivable.json (Tools/make_vehicles.py + Tools/ue_import_vehicles.py). */
struct FGalliVehicleSpec
{
	FString Name;
	FString Display;
	bool bBike = false;
	bool bPersonalUse = false;
	FString BodyMesh;
	FBox BodyBox = FBox(FVector(-200, -90, 20), FVector(200, 90, 150)); // cm, model frame (origin = bottom centre)
	float MassKg = 1000.f;
	float TorqueNm = 200.f;
	float MaxRpm = 6000.f;
	FString Drive = TEXT("fwd");
	TArray<FGalliPhysWheel> PhysWheels;
	TArray<FGalliVisualWheel> VisualWheels;
	TArray<FString> ParkedMeshes; // street asset names (/Game/Butwal/Street/<Name>/...) this vehicle replaces when entered
};

/** Chaos wheel classes. Radius / offsets are set per vehicle at runtime (AdditionalOffset, SetWheelRadius). */
UCLASS()
class UGalliWheelFront : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UGalliWheelFront(const FObjectInitializer& OI);
};

UCLASS()
class UGalliWheelRear : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UGalliWheelRear(const FObjectInitializer& OI);
};

UCLASS()
class UGalliBikeWheelFront : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UGalliBikeWheelFront(const FObjectInitializer& OI);
};

UCLASS()
class UGalliBikeWheelRear : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UGalliBikeWheelRear(const FObjectInitializer& OI);
};

/**
 * Chaos wheeled movement for a non-skeletal body. Stock Chaos applies suspension through per-wheel suspension
 * constraints that it only creates in FixupSkeletalMesh() for a skeletal mesh with a physics asset; on a box / static
 * body no constraint exists and no suspension force is applied (vehicle test 20261014: every car lay on its chassis
 * box, wheels fully compressed, 0 km/h). This creates the same constraints for any simulating body.
 */
UCLASS()
class UGalliVehicleMovement : public UChaosWheeledVehicleMovementComponent
{
	GENERATED_BODY()
public:
	/** One-line state dump for -GalliVehicleTest. */
	FString DebugState();
protected:
	virtual void FixupSkeletalMesh() override;
	virtual void OnDestroyPhysicsState() override;
private:
	TArray<FPhysicsConstraintHandle> GalliConstraints; // the base class keeps its own handles private
};

/**
 * Data-driven drivable vehicle. Chaos wheeled vehicle simulated on a box chassis (no skeletal mesh / physics asset
 * needed: Chaos accepts any simulating primitive as the updated component and takes wheel positions from
 * AdditionalOffset when no bone is named). The body static mesh and one static mesh per wheel are attached as visuals;
 * the wheels are turned from the Chaos wheel state every frame (same convention as the template's WheelController).
 * Bikes: four hidden stabiliser wheels (±30 cm) carry the bike, the two visible wheels follow the left ones, and the
 * body leans into turns visually (physics stays upright).
 * Input: the VehicleTemplate's Enhanced Input actions (IMC_Vehicle_Default, added by AGalliPlayerController).
 */
UCLASS()
class AGalliVehicle : public APawn
{
	GENERATED_BODY()

public:
	AGalliVehicle();

	/** Specs from Data/vehicles_drivable.json, filtered by Data/vehicles_config.json include_personal. Cached. */
	static const TArray<FGalliVehicleSpec>& GetSpecs(bool bReload = false);
	static int32 FindSpecForParkedMesh(const FString& StreetAssetName);

	/** Spawns spec SpecIndex so that its model origin (bottom centre) lands on ModelOrigin. */
	static AGalliVehicle* SpawnVehicle(UWorld* World, int32 SpecIndex, const FTransform& ModelOrigin);

	int32 GetSpecIndex() const { return SpecIndex; }
	UChaosWheeledVehicleMovementComponent* GetVehicleMovement() const { return Movement; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

private:
	void ApplySpec();
	void UpdateVisuals(float DeltaSeconds);

	void OnThrottle(const FInputActionValue& V);
	void OnThrottleEnd(const FInputActionValue& V);
	void OnBrake(const FInputActionValue& V);
	void OnBrakeEnd(const FInputActionValue& V);
	void OnSteer(const FInputActionValue& V);
	void OnSteerEnd(const FInputActionValue& V);
	void OnHandbrake(const FInputActionValue& V);
	void OnHandbrakeEnd(const FInputActionValue& V);
	void OnLook(const FInputActionValue& V);
	void OnResetVehicle(const FInputActionValue& V);
	void OnToggleCamera(const FInputActionValue& V);

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UBoxComponent> Chassis;
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<USceneComponent> LeanRoot;
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<USpringArmComponent> Arm;
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UChaosWheeledVehicleMovementComponent> Movement;
	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> WheelMeshes;

	UPROPERTY()
	TObjectPtr<UInputAction> IAThrottle;
	UPROPERTY()
	TObjectPtr<UInputAction> IABrake;
	UPROPERTY()
	TObjectPtr<UInputAction> IASteering;
	UPROPERTY()
	TObjectPtr<UInputAction> IAHandbrake;
	UPROPERTY()
	TObjectPtr<UInputAction> IALook;
	UPROPERTY()
	TObjectPtr<UInputAction> IAReset;
	UPROPERTY()
	TObjectPtr<UInputAction> IAToggleCamera;

	int32 SpecIndex = INDEX_NONE;
	FVector BoxCentre = FVector::ZeroVector; // model-frame centre of the chassis box (= actor origin)
	float Lean = 0.f;
	float LookYaw = 0.f;
	double LastLookTime = 0.0;
	bool bHoodCamera = false;
	float ChaseLength = 600.f;
};
