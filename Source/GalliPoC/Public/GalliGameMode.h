#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GalliGameMode.generated.h"

/** Butwal exploration: template third-person character + GalliPlayerController (cars, teleports). */
UCLASS()
class AGalliGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AGalliGameMode();
};
