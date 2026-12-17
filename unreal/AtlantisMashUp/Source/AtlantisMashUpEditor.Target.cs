using UnrealBuildTool;

public class AtlantisMashUpEditorTarget : TargetRules
{
	public AtlantisMashUpEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("AtlantisMashUp");
	}
}
