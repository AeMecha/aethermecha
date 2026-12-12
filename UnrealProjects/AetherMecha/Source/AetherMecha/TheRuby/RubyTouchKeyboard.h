#pragma once

#include "CoreMinimal.h"
#include "Engine/StaticMeshActor.h"
#include "RubyTouchKeyboard.generated.h"

class ASkeletalMeshActor;

/** The glass input surface sits at local Z = 0. Its material reads both hands in tablet space. */
UCLASS()
class AETHERMECHA_API ARubyTouchKeyboard : public AStaticMeshActor
{
	GENERATED_BODY()

public:
	ARubyTouchKeyboard();

	UPROPERTY(EditInstanceOnly, Category="Tablet")
	TObjectPtr<ASkeletalMeshActor> Operator;

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual bool ShouldTickIfViewportsOnly() const override { return true; }
};
