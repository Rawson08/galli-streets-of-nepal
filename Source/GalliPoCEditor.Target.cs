using UnrealBuildTool;
public class GalliPoCEditorTarget : TargetRules
{
	public GalliPoCEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new string[] { "GalliPoC", "GalliEditor" });
	}
}

