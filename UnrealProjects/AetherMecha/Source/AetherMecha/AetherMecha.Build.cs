// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class AetherMecha : ModuleRules
{
	public AetherMecha(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"AIModule",
			"StateTreeModule",
			"GameplayStateTreeModule",
			"UMG",
			"Slate"
		});

		PrivateDependencyModuleNames.AddRange(new string[] { "LevelSequence", "MovieScene" });

		PublicIncludePaths.AddRange(new string[] {
			"AetherMecha",
			"AetherMecha/Variant_Platforming",
			"AetherMecha/Variant_Platforming/Animation",
			"AetherMecha/Variant_Combat",
			"AetherMecha/Variant_Combat/AI",
			"AetherMecha/Variant_Combat/Animation",
			"AetherMecha/Variant_Combat/Gameplay",
			"AetherMecha/Variant_Combat/Interfaces",
			"AetherMecha/Variant_Combat/UI",
			"AetherMecha/Variant_SideScrolling",
			"AetherMecha/Variant_SideScrolling/AI",
			"AetherMecha/Variant_SideScrolling/Gameplay",
			"AetherMecha/Variant_SideScrolling/Interfaces",
			"AetherMecha/Variant_SideScrolling/UI"
		});

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute set to true
	}
}
