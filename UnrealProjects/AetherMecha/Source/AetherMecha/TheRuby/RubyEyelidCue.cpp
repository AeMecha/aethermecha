#include "TheRuby/RubyEyelidCue.h"

#include "Algo/BinarySearch.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"

void ARubyEyelidCue::SetPerformanceSeconds(float Seconds)
{
	PerformanceSeconds = Seconds;
	static const FName Blink(TEXT("RubyBlink"));
	for (const FRubyEyelidPart& Part : Cast)
	{
		if (!IsValid(Part.Performer) || Part.Duration <= 0.f)
		{
			continue;
		}
		const int32 Index = Algo::UpperBound(Part.Onsets, Seconds) - 1;
		float Weight = 0.f;
		if (Index >= 0)
		{
			const float Phase = (Seconds - Part.Onsets[Index]) / Part.Duration;
			if (Phase < 1.f)
			{
				// A quick downstroke, a short seal, then a softer reopening.
				Weight = FMath::SmoothStep(0.f, 0.31f, Phase) * (1.f - FMath::SmoothStep(0.48f, 1.f, Phase));
			}
		}
		Part.Performer->GetSkeletalMeshComponent()->SetMorphTarget(Blink, Weight);
	}
}
