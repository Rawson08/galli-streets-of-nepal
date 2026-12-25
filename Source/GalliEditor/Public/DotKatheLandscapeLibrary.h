#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "DotKatheLandscapeLibrary.generated.h"
class ALandscape;
UCLASS()
class UDotKatheLandscapeLibrary : public UBlueprintFunctionLibrary
{
 GENERATED_BODY()
public:
 UFUNCTION(BlueprintCallable, Category="Galli|KatheReview")
 static TArray<int32> ReadKatheHeights(ALandscape* Landscape, int32 X, int32 Y, int32 Width, int32 Height);
 UFUNCTION(BlueprintCallable, Category="Galli|KatheReview")
 static bool PatchKatheHeights(ALandscape* Landscape, int32 X, int32 Y, int32 Width, int32 Height, const TArray<int32>& Expected, const TArray<int32>& Target);
};
