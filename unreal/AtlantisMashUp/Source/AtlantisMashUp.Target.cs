using UnrealBuildTool;

public class AtlantisMashUpTarget : TargetRules
{
	public AtlantisMashUpTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("AtlantisMashUp");
	}
}
