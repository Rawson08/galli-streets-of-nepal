using UnrealBuildTool;
public class GalliPoC : ModuleRules
{
	public GalliPoC(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "Json", "ChaosVehicles", "AudioMixer", "PhysicsCore", "Chaos", "AIModule", "NavigationSystem" });
	}
}
