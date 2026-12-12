#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RubyCrowdConductor.generated.h"

class ALevelSequenceActor;
class ASkeletalMeshActor;
class UAnimSequence;

USTRUCT(BlueprintType)
struct FRubyDancePart
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category="Choreography")
	TObjectPtr<ASkeletalMeshActor> Performer;

	/** One musical beat occupies half a second in these authored loops. */
	UPROPERTY(EditAnywhere, Category="Choreography")
	TObjectPtr<UAnimSequence> Loop;

	UPROPERTY(EditAnywhere, Category="Choreography", meta=(ClampMin="0"))
	int32 BeatOffset = 0;

};

/** Samples all of the house choreography from the same sequence clock as the music and lights. */
UCLASS()
class AETHERMECHA_API ARubyCrowdConductor : public AActor
{
	GENERATED_BODY()

public:
	ARubyCrowdConductor();

	UPROPERTY(EditInstanceOnly, Category="Choreography")
	TObjectPtr<ALevelSequenceActor> HouseShow;

	/** Seconds on the soundtrack at each consecutive beat, including the intro and tail. */
	UPROPERTY(EditInstanceOnly, Category="Choreography")
	TArray<float> BeatTimes;

	UPROPERTY(EditInstanceOnly, Category="Choreography")
	TArray<FRubyDancePart> Cast;

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
};
