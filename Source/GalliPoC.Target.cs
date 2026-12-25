using UnrealBuildTool;
public class GalliPoCTarget : TargetRules
{
	public GalliPoCTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("GalliPoC");
	}
}
