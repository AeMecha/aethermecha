#include "TheRuby/RubyCrowdConductor.h"

#include "Algo/BinarySearch.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"

ARubyCrowdConductor::ARubyCrowdConductor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
}

void ARubyCrowdConductor::BeginPlay()
{
	Super::BeginPlay();
	if (!HouseShow || BeatTimes.Num() < 2)
	{
		SetActorTickEnabled(false);
		return;
	}

	for (const FRubyDancePart& Part : Cast)
	{
		if (!IsValid(Part.Performer) || !Part.Loop || Part.Loop->GetPlayLength() <= 0.f)
		{
			continue;
		}
		USkeletalMeshComponent* Mesh = Part.Performer->GetSkeletalMeshComponent();
		Mesh->PlayAnimation(Part.Loop, true);
		Mesh->SetPlayRate(0.f);
		Mesh->AddTickPrerequisiteActor(this);
	}
}

void ARubyCrowdConductor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const ULevelSequencePlayer* Player = IsValid(HouseShow) ? HouseShow->GetSequencePlayer() : nullptr;
	if (!Player)
	{
		return;
	}

	const double Seconds = Player->GetCurrentTime().AsSeconds();
	const int32 Left = FMath::Clamp(Algo::UpperBound(BeatTimes, Seconds) - 1, 0, BeatTimes.Num() - 2);
	const double Step = BeatTimes[Left + 1] - BeatTimes[Left];
	if (Step <= 0.0)
	{
		return;
	}
	// Extrapolating the end intervals also covers the show's short audio pre-roll.
	const double Beat = Left + (Seconds - BeatTimes[Left]) / Step;
	for (const FRubyDancePart& Part : Cast)
	{
		if (!IsValid(Part.Performer) || !Part.Loop)
		{
			continue;
		}
		// Registration or a mesh refresh can replace the single-node instance during playback.
		UAnimSingleNodeInstance* Instance = Part.Performer->GetSkeletalMeshComponent()->GetSingleNodeInstance();
		const double Length = Part.Loop->GetPlayLength();
		if (Instance && Length > 0.0)
		{
			const double Time = FMath::Fmod((Beat + Part.BeatOffset) * 0.5, Length);
			Instance->SetPosition(static_cast<float>(Time < 0.0 ? Time + Length : Time), false);
		}
	}
}
