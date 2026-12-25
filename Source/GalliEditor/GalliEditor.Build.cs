using UnrealBuildTool;

public class GalliEditor : ModuleRules
{
	public GalliEditor(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });
		PrivateDependencyModuleNames.AddRange(new string[] {
			"UnrealEd", "Landscape", "LandscapeEditor", "MeshDescription", "StaticMeshDescription", "PhysicsCore", "AssetRegistry", "Foliage"
		});
	}
}
