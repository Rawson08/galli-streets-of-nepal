#include "GalliGameMode.h"

#include "GalliPlayerController.h"
#include "GalliHUD.h"
#include "UObject/ConstructorHelpers.h"

AGalliGameMode::AGalliGameMode()
{
	static ConstructorHelpers::FClassFinder<APawn> Walker(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
	if (Walker.Class)
	{
		DefaultPawnClass = Walker.Class;
	}
	PlayerControllerClass = AGalliPlayerController::StaticClass();
	HUDClass = AGalliHUD::StaticClass();
}
