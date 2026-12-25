#include "DotKatheLandscapeLibrary.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "LandscapeEdit.h"
#include "LandscapeEditLayer.h"
#include "LandscapeComponent.h"
#include "Engine/Texture2D.h"
#include "UObject/Package.h"
namespace {
bool Valid(ALandscape* L,int32 X,int32 Y,int32 W,int32 H) {
 if(!L || !L->GetLandscapeInfo() || W<3 || H<3 || W>256 || H>256 || L->GetEditLayers().Num()!=1) return false;
 const FVector A=L->LandscapeActorToWorld().TransformPosition(FVector(X,Y,0));
 const FVector B=L->LandscapeActorToWorld().TransformPosition(FVector(X+W-1,Y+H-1,0));
 return A.X>=-8000 && B.X<=10000 && A.Y>=-74000 && B.Y<=-61000;
}
}
TArray<int32> UDotKatheLandscapeLibrary::ReadKatheHeights(ALandscape* L,int32 X,int32 Y,int32 W,int32 H) {
 TArray<int32> Out; if(!Valid(L,X,Y,W,H)) return Out;
 TArray<uint16> Data;Data.SetNumZeroed(W*H);
 FHeightmapAccessor<false> Access(L->GetLandscapeInfo());Access.SetEditLayer(L->GetEditLayer(0)->GetGuid());
 Access.GetDataFast(X,Y,X+W-1,Y+H-1,Data.GetData());
 Out.Reserve(Data.Num());for(uint16 V:Data) Out.Add(V);return Out;
}
bool UDotKatheLandscapeLibrary::PatchKatheHeights(ALandscape* L,int32 X,int32 Y,int32 W,int32 H,const TArray<int32>& Expected,const TArray<int32>& Target) {
 if(!Valid(L,X,Y,W,H) || !L->GetOutermost()->GetName().StartsWith(TEXT("/Game/DotReview_LocalFix_v002/KatheReview_v190/")) || Expected.Num()!=W*H || Target.Num()!=W*H) return false;
 if(ReadKatheHeights(L,X,Y,W,H)!=Expected) return false;
 TSet<ULandscapeComponent*> Components;FLandscapeEditDataInterface Edit(L->GetLandscapeInfo());Edit.GetComponentsInRegion(X,Y,X+W-1,Y+H-1,&Components);
 for(ULandscapeComponent* C:Components) if(!C->GetHeightmap() || C->GetHeightmap()->GetOutermost()!=L->GetOutermost()) return false;
 TArray<uint16> Data;Data.Reserve(Target.Num());
 for(int32 I=0;I<Target.Num();++I) {
  if(Target[I]<0 || Target[I]>65535 || Target[I]>Expected[I] || (Expected[I]-Target[I])*L->GetActorScale3D().Z/128.0>800.0) return false;
  int32 Row=I/W,Col=I%W;if((Row==0 || Row==H-1 || Col==0 || Col==W-1) && Target[I]!=Expected[I]) return false;
  Data.Add(static_cast<uint16>(Target[I]));
 }
 L->Modify();for(ULandscapeComponent* C:Components){C->Modify();C->GetHeightmap()->Modify();}
 {FHeightmapAccessor<false> Access(L->GetLandscapeInfo());Access.SetEditLayer(L->GetEditLayer(0)->GetGuid());Access.SetData(X,Y,X+W-1,Y+H-1,Data.GetData());Access.Flush();}
 L->RequestLayersContentUpdate(ELandscapeLayerUpdateMode::Update_All);L->MarkPackageDirty();return true;
}
