using UnrealBuildTool;

public class AtlantisMashUp : ModuleRules
{
	public AtlantisMashUp(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core", "CoreUObject", "Engine", "InputCore", "Slate", "SlateCore",
			"Sockets", "Networking", "WebSockets", "HTTP", "Json", "ImageWrapper"
		});
	}
}
