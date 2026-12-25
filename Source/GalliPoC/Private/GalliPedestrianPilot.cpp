#include "GalliPedestrianPilot.h"
#include "GalliVehicle.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Navigation/CrowdFollowingComponent.h"
#include "Navigation/PathFollowingComponent.h"
#include "NavigationSystem.h"
#include "NavigationPath.h"
#include "NavModifierComponent.h"
#include "NavAreas/NavArea_Null.h"
#include "AI/NavigationSystemBase.h"
#include "AITypes.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
#include "UObject/ConstructorHelpers.h"

void GalliBeginCyclePackagedQA(UWorld* World);
void GalliBeginDanavPackagedQA(UWorld* World);

AGalliPilotController::AGalliPilotController(const FObjectInitializer& OI):Super(OI)
{
 if(auto* Crowd=Cast<UCrowdFollowingComponent>(GetPathFollowingComponent()))
 {
  Crowd->SetCrowdAvoidanceQuality(ECrowdAvoidanceQuality::Medium);
  Crowd->SetCrowdSeparation(true);Crowd->SetCrowdSeparationWeight(2.f);
  Crowd->SetCrowdAnticipateTurns(true);Crowd->SetCrowdOptimizeVisibility(true);
  Crowd->SetCrowdCollisionQueryRange(400.f);
 }
}
void AGalliPilotController::OnMoveCompleted(FAIRequestID ID,const FPathFollowingResult& Result)
{
 Super::OnMoveCompleted(ID,Result);
 if(auto* Ped=Cast<AGalliPilotPedestrian>(GetPawn()))Ped->CompletedMove(Result.IsSuccess());
}
AGalliPilotPedestrian::AGalliPilotPedestrian()
{
 PrimaryActorTick.bCanEverTick=true;
 AIControllerClass=AGalliPilotController::StaticClass();
 AutoPossessAI=EAutoPossessAI::PlacedInWorldOrSpawned;
 AutoPossessPlayer=EAutoReceiveInput::Disabled;
 bUseControllerRotationYaw=false;
 GetCapsuleComponent()->InitCapsuleSize(32.f,90.f);
 GetCapsuleComponent()->SetCanEverAffectNavigation(false);
 GetMesh()->SetCanEverAffectNavigation(false);
 GetCharacterMovement()->bOrientRotationToMovement=true;
 GetCharacterMovement()->RotationRate=FRotator(0,360,0);
 GetCharacterMovement()->MaxWalkSpeed=100;
 GetCharacterMovement()->bUseRVOAvoidance=false;
 static ConstructorHelpers::FClassFinder<ACharacter> Template(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
 if(Template.Class)
 {
  const auto* CDO=Template.Class->GetDefaultObject<ACharacter>();
  if(auto* M=CDO->GetMesh())
  {
   GetMesh()->SetSkeletalMeshAsset(M->GetSkeletalMeshAsset());
   GetMesh()->SetAnimInstanceClass(M->GetAnimClass());
   GetMesh()->SetRelativeTransform(M->GetRelativeTransform());
  }
 }
}
void AGalliPilotPedestrian::BeginPlay()
{
 Super::BeginPlay();
 GalliBeginCyclePackagedQA(GetWorld());
 GalliBeginDanavPackagedQA(GetWorld());
 TArray<AGalliPilotPedestrian*> All;
 for(TActorIterator<AGalliPilotPedestrian> It(GetWorld());It;++It)All.Add(*It);
 All.Sort([](const AGalliPilotPedestrian& A,const AGalliPilotPedestrian& B){return A.GetName()<B.GetName();});
 if(All.IndexOfByKey(this)>=8)
 {
  Idle(TEXT("Eight-agent cap"));SetActorEnableCollision(false);SetActorHiddenInGame(true);SetActorTickEnabled(false);return;
 }
 RestartRoute();
}
void AGalliPilotPedestrian::RestartRoute()
{
 bActiveRequest=false;
 if(auto* C=Cast<AAIController>(GetController()))C->StopMovement();
 CurrentWaypoint=bStartAtFarEnd?0:FMath::Max(0,Waypoints.Num()-1);
 Direction=bStartAtFarEnd?1:-1;Retries=0;WaypointVisits=0;Circuits=0;RecoveryCount=0;bSawFarEnd=false;
 StopReason.Empty();PilotState=EGalliPilotState::Waiting;bPaused=false;
 NextAction=GetWorld()->GetTimeSeconds()+1.+StaggerSeconds;
 ProgressLocation=GetActorLocation();LastProgressTime=GetWorld()->GetTimeSeconds();
}
void AGalliPilotPedestrian::PausePilot(bool Pause)
{
 bPaused=Pause;bActiveRequest=false;
 if(auto* C=Cast<AAIController>(GetController()))C->StopMovement();
 GetCharacterMovement()->StopMovementImmediately();
 if(!Pause){PilotState=EGalliPilotState::Waiting;NextAction=GetWorld()->GetTimeSeconds()+StaggerSeconds;}
}
void AGalliPilotPedestrian::Idle(const FString& Reason)
{
 PilotState=EGalliPilotState::SafeIdle;StopReason=Reason;bActiveRequest=false;
 if(auto* C=Cast<AAIController>(GetController()))C->StopMovement();
 GetCharacterMovement()->StopMovementImmediately();
 UE_LOG(LogTemp,Warning,TEXT("GALLIPILOT %s safe idle: %s"),*GetName(),*Reason);
}
void AGalliPilotPedestrian::Recover(const FString& Reason)
{
 bActiveRequest=false;PilotState=EGalliPilotState::Recovering;
 if(auto* C=Cast<AAIController>(GetController()))C->StopMovement();
 GetCharacterMovement()->StopMovementImmediately();
 if(Retries>=2){Idle(Reason);return;}
 ++Retries;++RecoveryCount;NextAction=GetWorld()->GetTimeSeconds()+.5+StaggerSeconds;
 UE_LOG(LogTemp,Display,TEXT("GALLIPILOT %s retry %d: %s"),*GetName(),Retries,*Reason);
}
void AGalliPilotPedestrian::IssueMove()
{
 if(Waypoints.Num()<2){Idle(TEXT("No authored route"));return;}
 if(bUsesVehicleCrossing&&!bTrafficGateOpen){Idle(TEXT("Vehicle crossing has no open safety gate"));return;}
 auto* C=Cast<AAIController>(GetController());
 if(!C){Recover(TEXT("Controller not ready"));return;}
 const FVector Goal=Waypoints[CurrentWaypoint];
 auto* Path=UNavigationSystemV1::FindPathToLocationSynchronously(this,GetActorLocation(),Goal,C);
 if(!Path||!Path->IsValid()||Path->IsPartial()){Recover(TEXT("Complete path unavailable"));return;}
 FAIMoveRequest Request(Goal);Request.SetUsePathfinding(true);Request.SetAllowPartialPath(false);
 Request.SetAcceptanceRadius(25.f);Request.SetReachTestIncludesAgentRadius(false);Request.SetProjectGoalLocation(true);
 PilotState=EGalliPilotState::Walking;bActiveRequest=true;
 GetCharacterMovement()->MaxWalkSpeed=WalkSpeedCmS;
 ProgressLocation=GetActorLocation();LastProgressTime=GetWorld()->GetTimeSeconds();
 const auto Result=C->MoveTo(Request);
 if(Result.Code==EPathFollowingRequestResult::Failed)Recover(TEXT("MoveTo rejected"));
 else if(Result.Code==EPathFollowingRequestResult::AlreadyAtGoal)CompletedMove(true);
}
void AGalliPilotPedestrian::CompletedMove(bool Success)
{
 if(!bActiveRequest||PilotState!=EGalliPilotState::Walking)return;
 bActiveRequest=false;
 if(!Success){Recover(TEXT("Move did not complete"));return;}
 if(FVector::Dist2D(GetActorLocation(),Waypoints[CurrentWaypoint])>70.f){Recover(TEXT("Move ended away from goal"));return;}
 ++WaypointVisits;Retries=0;
 if(CurrentWaypoint==Waypoints.Num()-1)bSawFarEnd=true;
 if(CurrentWaypoint==0&&bSawFarEnd){++Circuits;bSawFarEnd=false;}
 if(CurrentWaypoint+Direction<0||CurrentWaypoint+Direction>=Waypoints.Num())Direction*=-1;
 CurrentWaypoint+=Direction;PilotState=EGalliPilotState::Waiting;
 NextAction=GetWorld()->GetTimeSeconds()+1.+StaggerSeconds;
 UE_LOG(LogTemp,Display,TEXT("GALLIPILOT %s waypoint visits=%d circuits=%d"),*GetName(),WaypointVisits,Circuits);
}
void AGalliPilotPedestrian::Tick(float Dt)
{
 Super::Tick(Dt);
 if(bPaused||PilotState==EGalliPilotState::SafeIdle)return;
 const double Now=GetWorld()->GetTimeSeconds();
 if(PilotState==EGalliPilotState::Waiting||PilotState==EGalliPilotState::Recovering)
 {if(Now>=NextAction)IssueMove();return;}
 if(Now<NextWatchdog)return;
 NextWatchdog=Now+1.;
 if(FVector::DistSquared2D(GetActorLocation(),ProgressLocation)>FMath::Square(10.f))
 {ProgressLocation=GetActorLocation();LastProgressTime=Now;}
 if(Now-LastProgressTime>=3.)Recover(TEXT("Three seconds without progress"));
}
AGalliPilotNavBounds::AGalliPilotNavBounds()
{
 BoundsBox=CreateDefaultSubobject<UBoxComponent>(TEXT("PilotBounds"));
 BoundsBox->SetupAttachment(RootComponent);BoundsBox->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 BoundsBox->SetCanEverAffectNavigation(false);BoundsBox->SetBoxExtent(FVector(2500,2500,200));
}
void AGalliPilotNavBounds::ConfigureBounds(FVector Extent)
{
 BoundsBox->SetBoxExtent(Extent,true);BoundsBox->UpdateBounds();
 if(auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld()))Nav->OnNavigationBoundsUpdated(this);
}
AGalliPilotNullArea::AGalliPilotNullArea()
{
 AreaBox=CreateDefaultSubobject<UBoxComponent>(TEXT("Area"));RootComponent=AreaBox;
 AreaBox->SetBoxExtent(FVector(100));AreaBox->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
 AreaBox->SetCollisionResponseToAllChannels(ECR_Ignore);AreaBox->SetCanEverAffectNavigation(true);
 Modifier=CreateDefaultSubobject<UNavModifierComponent>(TEXT("NullNavigation"));Modifier->SetAreaClass(UNavArea_Null::StaticClass());
}
void AGalliPilotNullArea::ConfigureArea(FVector Extent)
{
 AreaBox->SetBoxExtent(Extent,true);AreaBox->UpdateBounds();
 Modifier->UpdateNavigationBounds();Modifier->ForceNavigationRelevancy(true);
}
bool UGalliPilotLibrary::BuildPilotNavigation(UObject* Context)
{
#if WITH_EDITOR
 UWorld* World=Context?Context->GetWorld():nullptr;if(!World)return false;
 auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
 if(!Nav){FNavigationSystem::AddNavigationSystemToWorld(*World,FNavigationSystemRunMode::EditorMode);Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);}
 if(!Nav)return false;
 if(Nav->IsNavigationBuildingLocked(uint8(~ENavigationBuildLock::NoUpdateInEditor))||Nav->IsNavigationRegisterLocked())return false;
 for(TActorIterator<AGalliPilotNullArea> It(World);It;++It)
 {
  It->Modifier->UpdateNavigationBounds();It->Modifier->ForceNavigationRelevancy(true);
 }
 for(TActorIterator<AGalliPilotNavBounds> It(World);It;++It)Nav->OnNavigationBoundsUpdated(*It);
 Nav->ProcessPendingOctreeUpdates();Nav->Build();return !Nav->IsNavigationBuildInProgress();
#else
 return false;
#endif
}
bool UGalliPilotLibrary::PilotNavigationReady(UObject* Context)
{
 const auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(Context?Context->GetWorld():nullptr);
 return Nav&&!Nav->IsNavigationBuildingLocked(uint8(~ENavigationBuildLock::NoUpdateInEditor))&&!const_cast<UNavigationSystemV1*>(Nav)->IsNavigationBuildInProgress();
}
TArray<FVector> UGalliPilotLibrary::CompletePath(UObject* Context,FVector Start,FVector Goal)
{
 auto* Path=UNavigationSystemV1::FindPathToLocationSynchronously(Context,Start,Goal);
 return Path&&Path->IsValid()&&!Path->IsPartial()?Path->PathPoints:TArray<FVector>();
}
FVector UGalliPilotLibrary::PilotRawFrameTimes(UObject* Context)
{
 UWorld* World=Context?Context->GetWorld():nullptr;
 auto* Viewport=World?World->GetGameViewport():nullptr;
 if(Viewport&&!Viewport->IsStatEnabled(TEXT("unit")))
 {
  TArray<FString> Stats=*Viewport->GetEnabledStats();Stats.AddUnique(TEXT("unit"));Viewport->SetEnabledStats(Stats);
 }
 const auto* Unit=Viewport?Viewport->GetStatUnitData():nullptr;
 return Unit?FVector(Unit->RawGameThreadTime,Unit->RawFrameTime,Unit->RawRenderThreadTime):FVector::ZeroVector;
}

APawn* UGalliPilotLibrary::SpawnReviewVehicle(UObject* Context,int32 SpecIndex,FTransform ModelOrigin)
{
 UWorld* World=Context?Context->GetWorld():nullptr;
 if(!World||!World->IsGameWorld())return nullptr;
 return AGalliVehicle::SpawnVehicle(World,SpecIndex,ModelOrigin);
}
