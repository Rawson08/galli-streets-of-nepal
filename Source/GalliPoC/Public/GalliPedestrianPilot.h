#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DetourCrowdAIController.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "GalliPedestrianPilot.generated.h"
class UBoxComponent;
class UNavModifierComponent;
struct FPathFollowingResult;

UENUM(BlueprintType)
enum class EGalliPilotState : uint8 { Waiting, Walking, Recovering, SafeIdle };

UCLASS()
class GALLIPOC_API AGalliPilotController : public ADetourCrowdAIController
{
 GENERATED_BODY()
public:
 AGalliPilotController(const FObjectInitializer& ObjectInitializer=FObjectInitializer::Get());
 virtual void OnMoveCompleted(FAIRequestID RequestID,const FPathFollowingResult& Result) override;
};

UCLASS(Blueprintable)
class GALLIPOC_API AGalliPilotPedestrian : public ACharacter
{
 GENERATED_BODY()
public:
 AGalliPilotPedestrian();
 virtual void BeginPlay() override;
 virtual void Tick(float DeltaSeconds) override;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Pilot") TArray<FVector> Waypoints;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Pilot") float WalkSpeedCmS=100.f;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Pilot") float StaggerSeconds=0.f;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Pilot") bool bStartAtFarEnd=false;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Pilot") bool bUsesVehicleCrossing=false;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Pilot") bool bTrafficGateOpen=false;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Pilot") EGalliPilotState PilotState=EGalliPilotState::Waiting;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Pilot") int32 WaypointVisits=0;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Pilot") int32 Circuits=0;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Pilot") int32 RecoveryCount=0;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Pilot") int32 CurrentWaypoint=0;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly,Category="Pilot") FString StopReason;
 UFUNCTION(BlueprintCallable,Category="Pilot") void RestartRoute();
 UFUNCTION(BlueprintCallable,Category="Pilot") void PausePilot(bool bPause);
 void CompletedMove(bool bSuccess);
private:
 void IssueMove();
 void Recover(const FString& Reason);
 void Idle(const FString& Reason);
 int32 Direction=1,Retries=0;
 bool bActiveRequest=false,bSawFarEnd=false,bPaused=false;
 double NextAction=0.,NextWatchdog=0.,LastProgressTime=0.;
 FVector ProgressLocation=FVector::ZeroVector;
};

UCLASS()
class GALLIPOC_API AGalliPilotNavBounds : public ANavMeshBoundsVolume
{
 GENERATED_BODY()
public:
 AGalliPilotNavBounds();
 UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> BoundsBox;
 UFUNCTION(BlueprintCallable,Category="Pilot") void ConfigureBounds(FVector HalfExtent);
};

UCLASS()
class GALLIPOC_API AGalliPilotNullArea : public AActor
{
 GENERATED_BODY()
public:
 AGalliPilotNullArea();
 UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> AreaBox;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UNavModifierComponent> Modifier;
 UFUNCTION(BlueprintCallable,Category="Pilot") void ConfigureArea(FVector HalfExtent);
};

UCLASS()
class GALLIPOC_API UGalliPilotLibrary : public UBlueprintFunctionLibrary
{
 GENERATED_BODY()
public:
 UFUNCTION(BlueprintCallable,Category="Pilot",meta=(WorldContext="WorldContextObject")) static bool BuildPilotNavigation(UObject* WorldContextObject);
 UFUNCTION(BlueprintCallable,Category="Pilot",meta=(WorldContext="WorldContextObject")) static bool PilotNavigationReady(UObject* WorldContextObject);
 UFUNCTION(BlueprintCallable,Category="Pilot",meta=(WorldContext="WorldContextObject")) static TArray<FVector> CompletePath(UObject* WorldContextObject,FVector Start,FVector Goal);
 UFUNCTION(BlueprintPure,Category="Pilot",meta=(WorldContext="WorldContextObject")) static FVector PilotRawFrameTimes(UObject* WorldContextObject);
 /** Review harness only: uses the existing runtime vehicle factory in a game world. */
 UFUNCTION(BlueprintCallable,Category="Review",meta=(WorldContext="WorldContextObject")) static APawn* SpawnReviewVehicle(UObject* WorldContextObject,int32 SpecIndex,FTransform ModelOrigin);
};
