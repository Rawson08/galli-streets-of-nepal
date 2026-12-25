// Opt-in packaged-game smoke check. No behavior changes without -GalliCycleQALog=.
#include "GalliPedestrianPilot.h"
#include "Tickable.h"
#include "Algo/Reverse.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonWriter.h"
#include "Serialization/JsonSerializer.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "UnrealClient.h"

namespace
{
TArray<TSharedPtr<FJsonValue>> QAVec(const FVector& V)
{ return {MakeShared<FJsonValueNumber>(V.X),MakeShared<FJsonValueNumber>(V.Y),MakeShared<FJsonValueNumber>(V.Z)}; }
struct FCycleRoute { FString Id; TArray<FVector> Points; };

class FCyclePackagedQA final : public FTickableGameObject
{
 TWeakObjectPtr<UWorld> World;
 TWeakObjectPtr<ACharacter> Player;
 TWeakObjectPtr<APlayerController> Controller;
 FString Output,Phase=TEXT("wait_player"),Error;
 TArray<FCycleRoute> Routes;
 TArray<TSharedPtr<FJsonValue>> Rows,Trace,Turns;
 TArray<FString> Images;
 double Started=FPlatformTime::Seconds(),At=0,RouteStart=0,LastProgress=0,Best=1.e30,NextTrace=0;
 float Half=90,Radius=35,OriginalSpeed=0;
 int32 RouteIndex=0,PointIndex=1,TurnIndex=0;
 bool bDone=false;
 static constexpr double Floor=184.2799285888672,Mid=4.002785149951233;
 FVector Position(double S,double T,double Z) const
 {
  constexpr double AE=-233.65778471879165,AN=-26.140849577795301,UE=-0.14307426916765517,UN=0.98971195481419827,VE=-0.98971195481419827,VN=-0.14307426916765517;
  return FVector((AN+UN*S+VN*T)*100.,(AE+UE*S+VE*T)*100.,Z*100.);
 }
 double Time() const { return World.IsValid()?World->GetTimeSeconds():0.; }
 void MoveStart(const FVector& Feet)
 {
  auto* P=Player.Get();P->GetCharacterMovement()->StopMovementImmediately();
  P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
  P->SetActorLocation(Feet+FVector(0,0,Half+5),false,nullptr,ETeleportType::TeleportPhysics);
 }
 void BeginImage(const FString& Name,const FString& Next)
 {
  Images.Add(FPaths::GetPath(Output)/Name);Phase=TEXT("image_warm_")+Next;At=Time();
 }
 bool NPCReady() const
 {
  int32 Count=0;
  for(TActorIterator<AGalliPilotPedestrian> It(World.Get());It;++It)
  { ++Count;if(It->WaypointVisits<2||It->Circuits<1||It->PilotState==EGalliPilotState::SafeIdle)return false; }
  return Count==6;
 }
 void Finish(const FString& Failure=FString())
 {
  if(bDone)return;bDone=true;Error=Failure;
  auto Root=MakeShared<FJsonObject>();Root->SetStringField(TEXT("error"),Error);
  bool Passed=Error.IsEmpty()&&Rows.Num()==4&&Turns.Num()==8&&NPCReady();
  for(const auto& R:Rows)Passed&=R->AsObject()->GetBoolField(TEXT("passed"));
  for(const auto& T:Turns)Passed&=!T->AsObject()->GetBoolField(TEXT("camera_blocked"));
  for(const auto& I:Images)Passed&=IFileManager::Get().FileSize(*I)>50000;
  Root->SetBoolField(TEXT("passed"),Passed);Root->SetStringField(TEXT("map"),World.IsValid()?World->GetMapName():TEXT("invalid"));
  Root->SetBoolField(TEXT("editor_process"),GIsEditor);Root->SetBoolField(TEXT("native_CharacterMovement"),true);
  Root->SetBoolField(TEXT("teleport_only_at_test_case_starts"),true);Root->SetBoolField(TEXT("no_Saved_Tour_writes"),true);
  Root->SetNumberField(TEXT("capsule_radius_cm"),Radius);Root->SetNumberField(TEXT("capsule_half_height_cm"),Half);
  Root->SetArrayField(TEXT("routes"),Rows);Root->SetArrayField(TEXT("camera_turns"),Turns);
  TArray<TSharedPtr<FJsonValue>> People,ImageRows;
  for(TActorIterator<AGalliPilotPedestrian> It(World.Get());It;++It)
  {
   auto N=MakeShared<FJsonObject>();N->SetStringField(TEXT("name"),It->GetName());N->SetNumberField(TEXT("visits"),It->WaypointVisits);N->SetNumberField(TEXT("circuits"),It->Circuits);
   N->SetNumberField(TEXT("recoveries"),It->RecoveryCount);N->SetBoolField(TEXT("safe_idle"),It->PilotState==EGalliPilotState::SafeIdle);N->SetArrayField(TEXT("position_cm"),QAVec(It->GetActorLocation()));People.Add(MakeShared<FJsonValueObject>(N));
  }
  for(const FString& I:Images)ImageRows.Add(MakeShared<FJsonValueString>(I));
  Root->SetArrayField(TEXT("NPCs"),People);Root->SetArrayField(TEXT("images"),ImageRows);Root->SetNumberField(TEXT("world_seconds"),Time());
  FString Text;auto Writer=TJsonWriterFactory<>::Create(&Text);FJsonSerializer::Serialize(Root,Writer);
  const bool Written=FFileHelper::SaveStringToFile(Text,*Output,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
  UE_LOG(LogTemp,Display,TEXT("DOTCYCLEQA completed passed=%d written=%d report=%s error=%s"),Passed,Written,*Output,*Error);
  if(Player.IsValid())Player->GetCharacterMovement()->MaxWalkSpeed=OriginalSpeed;
  FPlatformMisc::RequestExit(false);
 }
 void EndRoute(bool Passed,const FString& Reason)
 {
  auto R=MakeShared<FJsonObject>();R->SetStringField(TEXT("id"),Routes[RouteIndex].Id);R->SetBoolField(TEXT("passed"),Passed);R->SetStringField(TEXT("reason"),Reason);
  R->SetNumberField(TEXT("seconds"),Time()-RouteStart);R->SetArrayField(TEXT("trace"),Trace);Rows.Add(MakeShared<FJsonValueObject>(R));
  Player->GetCharacterMovement()->StopMovementImmediately();++RouteIndex;
  if(RouteIndex==1)BeginImage(TEXT("PACKAGED_CYCLE_INSIDE_v078.png"),TEXT("setup"));else Phase=TEXT("setup");
 }
public:
 FCyclePackagedQA(UWorld* InWorld,FString InOutput):World(InWorld),Output(MoveTemp(InOutput))
 {
  TArray<FVector> Entry={Position(Mid,-2,183.90058),Position(Mid,-.6,183.90058),Position(Mid,.30,Floor-.18),Position(Mid,1.3,Floor+.02),Position(Mid,3.,Floor+.02)};
  TArray<FVector> Reverse=Entry;Algo::Reverse(Reverse);
  Routes={{TEXT("walk_in"),Entry},{TEXT("walk_out"),Reverse},{TEXT("left_browse"),{Position(Mid,3,Floor+.02),Position(3,3,Floor+.02),Position(3,1.3,Floor+.02),Position(Mid,1.3,Floor+.02)}},{TEXT("right_browse"),{Position(Mid,3,Floor+.02),Position(5.1,3,Floor+.02),Position(5.1,1.3,Floor+.02),Position(Mid,1.3,Floor+.02)}}};
 }
 virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(FCyclePackagedQA,STATGROUP_Tickables); }
 virtual UWorld* GetTickableGameObjectWorld() const override { return World.Get(); }
 virtual bool IsTickable() const override { return !bDone&&World.IsValid(); }
 virtual void Tick(float DeltaTime) override
 {
  if(bDone||!World.IsValid())return;
  if(FPlatformTime::Seconds()-Started>220.){Finish(TEXT("220 second bounded smoke timeout"));return;}
  const double Now=Time();
  if(Phase==TEXT("wait_player"))
  {
   auto* P=UGameplayStatics::GetPlayerCharacter(World.Get(),0);auto* PC=UGameplayStatics::GetPlayerController(World.Get(),0);
   if(!P||!PC||Now<5.)return;Player=P;Controller=PC;Half=P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();Radius=P->GetCapsuleComponent()->GetScaledCapsuleRadius();OriginalSpeed=P->GetCharacterMovement()->MaxWalkSpeed;P->GetCharacterMovement()->MaxWalkSpeed=160.;
   MoveStart(Routes[0].Points[0]);PC->SetControlRotation(FRotator(-8,-98.2257805,0));BeginImage(TEXT("PACKAGED_CYCLE_OUTSIDE_v078.png"),TEXT("setup"));return;
  }
  if(Phase.StartsWith(TEXT("image_warm_")))
  { if(Now-At<3.)return;const FString Next=Phase.Mid(11);FScreenshotRequest::RequestScreenshot(Images.Last(),false,false,false);Phase=TEXT("image_wait_")+Next;At=Now;return; }
  if(Phase.StartsWith(TEXT("image_wait_")))
  { if(Now-At<2.)return;if(IFileManager::Get().FileSize(*Images.Last())<50000){if(Now-At>15.)Finish(TEXT("Native screenshot not delivered"));return;}const FString Next=Phase.Mid(11);Phase=Next;return; }
  if(!Player.IsValid()||!Controller.IsValid()){Finish(TEXT("Native player/controller lost"));return;}
  if(Phase==TEXT("setup"))
  {
   if(RouteIndex==Routes.Num()){TurnIndex=0;MoveStart(Position(Mid,2.7,Floor));Phase=TEXT("turn_setup");return;}
   MoveStart(Routes[RouteIndex].Points[0]);PointIndex=1;Best=1.e30;Trace.Empty();RouteStart=LastProgress=At=Now;NextTrace=0;Phase=TEXT("settle");return;
  }
  if(Phase==TEXT("settle")){if(Now-At<1.)return;LastProgress=Now;Phase=TEXT("move");return;}
  if(Phase==TEXT("move"))
  {
   const FVector Q=Player->GetActorLocation(),Target=Routes[RouteIndex].Points[PointIndex];FVector Direction=Target-Q;Direction.Z=0;const double Distance=Direction.Size();
   if(Now-RouteStart>=NextTrace){auto T=MakeShared<FJsonObject>();T->SetNumberField(TEXT("seconds"),Now-RouteStart);T->SetArrayField(TEXT("position_cm"),QAVec(Q));T->SetNumberField(TEXT("feet_z_model_m"),(Q.Z-Half)/100.);Trace.Add(MakeShared<FJsonValueObject>(T));NextTrace+=.5;}
   if(Distance<22&&FMath::Abs(Q.Z-Half-Target.Z)<45){++PointIndex;Best=1.e30;LastProgress=Now;if(PointIndex==Routes[RouteIndex].Points.Num())EndRoute(true,TEXT("All waypoints reached under packaged native CharacterMovement"));return;}
   if(Distance<Best-5){Best=Distance;LastProgress=Now;}
   if(Distance>1)Player->AddMovementInput(Direction/Distance,1,true);
   if(Now-LastProgress>5.){EndRoute(false,TEXT("No route progress for five seconds"));return;}
   if(Now-RouteStart>45.){EndRoute(false,TEXT("45 second route limit"));return;}
   if(Q.Z-Half<(Floor-.8)*100.)EndRoute(false,TEXT("Fell below expected support"));return;
  }
  if(Phase==TEXT("turn_setup"))
  { if(TurnIndex==8){Phase=TEXT("npc_wait");At=Now;return;}Controller->SetControlRotation(FRotator(-8,TurnIndex*45.,0));At=Now;Phase=TEXT("turn_wait");return; }
  if(Phase==TEXT("turn_wait"))
  {
   if(Now-At<.8)return;const FVector Cam=Controller->PlayerCameraManager->GetCameraLocation();FCollisionQueryParams Params(NAME_None,true,Player.Get());
   const bool Blocked=World->OverlapBlockingTestByChannel(Cam,FQuat::Identity,ECC_Visibility,FCollisionShape::MakeSphere(5),Params);
   auto T=MakeShared<FJsonObject>();T->SetNumberField(TEXT("yaw"),TurnIndex*45.);T->SetArrayField(TEXT("camera_cm"),QAVec(Cam));T->SetBoolField(TEXT("camera_blocked"),Blocked);Turns.Add(MakeShared<FJsonValueObject>(T));++TurnIndex;Phase=TEXT("turn_setup");return;
  }
  if(Phase==TEXT("npc_wait"))
  {
   if(!NPCReady()){if(Now-At>100.)Finish(TEXT("Six NPCs did not complete required visits/circuits"));return;}
   FVector Centre=FVector::ZeroVector,Along=FVector::ForwardVector;int32 Count=0;
   for(TActorIterator<AGalliPilotPedestrian> It(World.Get());It;++It){Centre+=It->GetActorLocation();++Count;if(It->Waypoints.Num()>1)Along=(It->Waypoints[1]-It->Waypoints[0]).GetSafeNormal2D();}
   Centre/=FMath::Max(1,Count);const FVector Side(-Along.Y,Along.X,0),CameraPosition=Centre+Side*1600+FVector(0,0,850);
   auto* Camera=World->SpawnActor<ACameraActor>(CameraPosition,(Centre-CameraPosition).Rotation());if(!Camera){Finish(TEXT("NPC review camera could not spawn"));return;}
   Camera->GetCameraComponent()->SetFieldOfView(75);Controller->SetViewTargetWithBlend(Camera,0);BeginImage(TEXT("PACKAGED_SIX_NPCS_v078.png"),TEXT("finish"));return;
  }
  if(Phase==TEXT("finish"))Finish();
 }
};
TUniquePtr<FCyclePackagedQA> CyclePackagedQA;
}

void GalliBeginCyclePackagedQA(UWorld* World)
{
#if !UE_BUILD_SHIPPING
 if(!World||!World->IsGameWorld()||CyclePackagedQA)return;
 FString Output;if(!FParse::Value(FCommandLine::Get(),TEXT("GalliCycleQALog="),Output))return;
 Output=FPaths::ConvertRelativePathToFull(Output);FPaths::NormalizeFilename(Output);
 if(!Output.StartsWith((FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir())/TEXT("QA/")),ESearchCase::IgnoreCase)||!Output.EndsWith(TEXT(".json"))||IFileManager::Get().FileExists(*Output))return;
 if(!IFileManager::Get().DirectoryExists(*FPaths::GetPath(Output)))return;
 CyclePackagedQA=MakeUnique<FCyclePackagedQA>(World,Output);
 UE_LOG(LogTemp,Display,TEXT("DOTCYCLEQA armed native packaged smoke report=%s"),*Output);
#endif
}
