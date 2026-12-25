#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "GalliPlayerController.generated.h"

class UInputMappingContext;
struct FGalliDriveTestState;
struct FGalliVehicleTestState;

USTRUCT()
struct FGalliTeleport
{
	GENERATED_BODY()
	FString Name;
	FVector Location = FVector::ZeroVector; // cm, UE world
	float Yaw = TNumericLimits<float>::Max(); // optional facing (UE yaw, deg); Max = not set
};

/**
 * Exploration controller for the Butwal build.
 * F = get in / out of the nearest car or of any parked drivable vehicle (the parked instance is swapped for a drivable
 * AGalliVehicle of the same model), C = bring the selected car, Shift+C = choose which car C brings
 * (UE template offroad + Data/vehicles_drivable.json),
 * 1-9/0 = teleport to Butwal places, T / Shift+T = next / previous place, H = help.
 * Places come from Data/teleports.json (written by Tools/make_meshes.py from butwal_data landmarks).
 */
UCLASS()
class AGalliPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	AGalliPlayerController();

protected:
	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;
	virtual void OnPossess(APawn* InPawn) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	void ToggleVehicle();
	void SpawnCar();
	void CycleCar();
	/** Parked drivable vehicle (ISM instance of a street mesh listed in vehicles_drivable.json) nearest to At within
	 * MaxDist cm: returns its spec index and instance world transform (model origin), or INDEX_NONE. */
	int32 FindParked(const FVector& At, double MaxDist, class UInstancedStaticMeshComponent*& OutIsm, int32& OutInstance,
		FTransform& OutXf, double& OutDist, bool bCarsOnly = false);
	void CacheParkedComponents();
	void TeleportTo(int32 Index);
	void NextPlace();
	void PrevPlace();
	void ShowHelp();
	void ApplyMappingContexts(APawn* InPawn);
	bool IsVehicle(const APawn* InPawn) const;
	bool GroundAt(const FVector& XY, FVector& OutGround) const;
	void LoadTeleports();
	void Say(const FString& Msg, float Seconds = 4.f) const;

	// Vehicle audio: two engine loops (on/off load) pitched by engine RPM, plus a horn on G.
	void StartEngineAudio(APawn* Car);
	void StopEngineAudio();
	void UpdateEngineAudio();
	void Horn();

	// Free-fly camera (V): no collision, WASD + mouse, E/Q up/down, Shift fast.
	void ToggleFly();
	void UpdateFly(float DeltaTime);
	UPROPERTY()
	TObjectPtr<APawn> FlyPawn;
	UPROPERTY()
	TObjectPtr<APawn> PreFlyPawn;
	UPROPERTY()
	TObjectPtr<class UAudioComponent> EngOn;
	UPROPERTY()
	TObjectPtr<class UAudioComponent> EngOff;
	UPROPERTY()
	TObjectPtr<class USoundBase> SndEngOn;
	UPROPERTY()
	TObjectPtr<class USoundBase> SndEngOff;
	UPROPERTY()
	TObjectPtr<class USoundBase> SndHorn;

	/** -GalliTour[=N]: visit the first N places (default all), screenshot each, log fps to Saved/Tour, then quit. */
	virtual void PlayerTick(float DeltaTime) override;
	void TourStep();
	bool bTour = false;
	int32 TourCount = 0;
	int32 TourIndex = -1;
	double TourPhaseStart = 0.0;
	double FrameTimeSum = 0.0;
	int32 FrameCount = 0;
	int32 SettleRetries = 0;
	double TourWaitStart = 0.0;
	TArray<FString> TourReport;
	bool bTourAerial = false;
	bool bTourShotRequested = false;
	bool bTourStarted = false;
	bool bTourVisited = false;
	FString TourSafeName() const;
	FString TourDir() const;
	UPROPERTY()
	TObjectPtr<class ACameraActor> TourCamera;

	/** -GalliDriveTest[=a,b,...] (Private/GalliDriveTest.cpp): at QA teleports a,b,... (1-based, default 43-47) drive the
	 * template car ~60 m along the stop heading at fixed throttle, then walk the pawn the same path; logs stuck/stop,
	 * max pitch/roll, wheel-contact loss and hit actors to Saved/Tour/<stamp>/drive.txt, then quits. */
	void DriveTestBegin();
	bool DriveTestTick(float DeltaTime);
	void DriveTestFinishStop(const TCHAR* Mode, double Seconds);
	UFUNCTION()
	void OnDriveHit(AActor* SelfActor, AActor* OtherActor, FVector NormalImpulse, const FHitResult& Hit);
	UFUNCTION()
	void OnWalkHit(class UPrimitiveComponent* HitComp, AActor* OtherActor, class UPrimitiveComponent* OtherComp,
		FVector NormalImpulse, const FHitResult& Hit);
	FGalliDriveTestState* DriveState = nullptr;  // plain heap state (not a UObject); freed in EndPlay / at the end
	UPROPERTY()
	TObjectPtr<APawn> DriveCar;

	/** -GalliVehicleTest[=stop] (Private/GalliVehicleTest.cpp): at QA teleport `stop` (1-based, default 45) spawn each
	 * AGalliVehicle spec on the road, settle 1.5 s, full throttle 5 s holding the stop heading; then the F test (walk up
	 * to the nearest parked drivable, F, drive 3 s, F out) and the C test (Shift+C to a spec, C, F, drive 3 s). Logs
	 * distance, top speed, wheel contact, pitch/roll, hits to Saved/Tour/<stamp>/vehicles.txt, then quits. */
	void VehicleTestBegin();
	bool VehicleTestTick(float DeltaTime);
	FGalliVehicleTestState* VehState = nullptr;
	UPROPERTY()
	TObjectPtr<APawn> VehTestCar;
	/** Ground under XY ignoring pawns and instanced props (trees, poles, parked vehicles): road / landscape surface. */
	bool RoadGroundAt(const FVector& XY, FVector& OutGround) const;
	void VehicleTestEnd();
	UFUNCTION()
	void OnVehTestHit(AActor* SelfActor, AActor* OtherActor, FVector NormalImpulse, const FHitResult& Hit);

	UPROPERTY()
	TObjectPtr<APawn> OnFootPawn;

	UPROPERTY()
	TSubclassOf<APawn> CarClass;

	UPROPERTY()
	TObjectPtr<UInputMappingContext> FootContext;
	UPROPERTY()
	TObjectPtr<UInputMappingContext> FootLookContext;
	UPROPERTY()
	TObjectPtr<UInputMappingContext> CarContext;
	UPROPERTY()
	TObjectPtr<UInputMappingContext> CarLookContext;

	/** 0 = UE template offroad car, k > 0 = AGalliVehicle spec k-1. */
	int32 CarChoice = 0;
	TArray<TPair<TWeakObjectPtr<class UInstancedStaticMeshComponent>, int32>> ParkedComponents;
	bool bParkedCached = false;

	TArray<FGalliTeleport> Places;
	int32 CurrentPlace = 0;
};
