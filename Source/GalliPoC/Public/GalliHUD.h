#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "GalliHUD.generated.h"

class UTexture2D;

/**
 * Compass strip (top centre) + north-up minimap (bottom right) with the player arrow and nearby place names.
 * Map image: Data/minimap.png (Tools/make_minimap.py), imported as /Game/Butwal/UI/T_Minimap; frame in Data/minimap.json.
 * World frame: UE X = north (cm), Y = east (cm), yaw 0 = north. M toggles the minimap zoom.
 */
UCLASS()
class AGalliHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void DrawHUD() override;
	void ToggleZoom() { bZoomedOut = !bZoomedOut; }
	void ToggleMap() { bShowMap = !bShowMap; }

private:
	void DrawCompass(float Yaw);
	void DrawMinimap(const FVector& Loc, float Yaw);

	UPROPERTY()
	TObjectPtr<UTexture2D> MapTex;
	double EastMin = 0, NorthMax = 0, MetresPerPx = 2.0;
	int32 MapW = 1, MapH = 1;
	bool bZoomedOut = false;
	bool bShowMap = true;
	struct FPlace { FString Name; double East, North; };
	TArray<FPlace> Places;
};
