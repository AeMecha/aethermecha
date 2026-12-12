#include "TheRuby/RubyRepairStation.h"

#include "Components/InputComponent.h"
#include "Components/SphereComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "LevelSequenceActor.h"
#include "LevelSequencePlayer.h"

ARubyRepairStation::ARubyRepairStation()
{
	InteractionArea = CreateDefaultSubobject<USphereComponent>(TEXT("InteractionArea"));
	SetRootComponent(InteractionArea);
	InteractionArea->InitSphereRadius(265.f);
	InteractionArea->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	InteractionArea->SetCollisionResponseToAllChannels(ECR_Ignore);
	InteractionArea->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	InteractionArea->SetGenerateOverlapEvents(true);
}

void ARubyRepairStation::BeginPlay()
{
	Super::BeginPlay();
	if (APlayerController* Player = UGameplayStatics::GetPlayerController(this, 0))
	{
		EnableInput(Player);
		InputComponent->BindKey(EKeys::E, IE_Pressed, this, &ARubyRepairStation::WatchRepair).bConsumeInput = false;
	}
}

void ARubyRepairStation::WatchRepair()
{
	const APawn* Pawn = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!Pawn || !InteractionArea->IsOverlappingActor(Pawn) || !IsValid(RepairScene))
	{
		return;
	}

	ULevelSequencePlayer* Player = RepairScene->GetSequencePlayer();
	if (Player && !Player->IsPlaying())
	{
		Player->SetPlaybackPosition(FMovieSceneSequencePlaybackParams(Player->GetStartTime().Time, EUpdatePositionMethod::Jump));
		Player->Play();
	}
}
