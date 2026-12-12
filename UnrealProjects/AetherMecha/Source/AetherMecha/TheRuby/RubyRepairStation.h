#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RubyRepairStation.generated.h"

class ALevelSequenceActor;
class USphereComponent;

UCLASS()
class AETHERMECHA_API ARubyRepairStation : public AActor
{
	GENERATED_BODY()

public:
	ARubyRepairStation();

	UPROPERTY(VisibleAnywhere, Category="Repair")
	TObjectPtr<USphereComponent> InteractionArea;

	UPROPERTY(EditInstanceOnly, Category="Repair")
	TObjectPtr<ALevelSequenceActor> RepairScene;

	virtual void BeginPlay() override;

	/** Start the shot from the beginning when the local player is beside the terminal. */
	UFUNCTION(BlueprintCallable, Category="Repair")
	void WatchRepair();
};
