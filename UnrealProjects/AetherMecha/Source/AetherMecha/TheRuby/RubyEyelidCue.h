#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RubyEyelidCue.generated.h"

class ASkeletalMeshActor;

USTRUCT(BlueprintType)
struct FRubyEyelidPart
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category="Performance")
	TObjectPtr<ASkeletalMeshActor> Performer;

	/** Increasing times in sequence seconds at which the upper lids start to lower. */
	UPROPERTY(EditAnywhere, Category="Performance")
	TArray<float> Onsets;

	UPROPERTY(EditAnywhere, Category="Performance")
	float Duration = 0.2f;
};

/** Drive eyelid shapes independently of the body clips, including when scrubbing the edit. */
UCLASS()
class AETHERMECHA_API ARubyEyelidCue : public AActor
{
	GENERATED_BODY()
public:
	UPROPERTY(EditAnywhere, Category="Performance")
	TArray<FRubyEyelidPart> Cast;

	UPROPERTY(EditAnywhere, Interp, Category="Performance", Setter=SetPerformanceSeconds)
	float PerformanceSeconds = 0.f;

	UFUNCTION(BlueprintCallable, CallInEditor, Category="Performance")
	void SetPerformanceSeconds(float Seconds);
};
