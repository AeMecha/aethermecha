#include "TheRuby/RubyTouchKeyboard.h"

#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"

namespace
{
	const FName LegacyPads[][4] = {
		{TEXT("LeftHandIndex4"), TEXT("LeftHandMiddle4"), TEXT("LeftHandRing4"), TEXT("LeftHandThumb4")},
		{TEXT("RightHandIndex4"), TEXT("RightHandMiddle4"), TEXT("RightHandRing4"), TEXT("RightHandThumb4")}
	};

	const FName JayPads[][4] = {
		{TEXT("J_Bip_L_Index3_end"), TEXT("J_Bip_L_Middle3_end"), TEXT("J_Bip_L_Ring3_end"), TEXT("J_Bip_L_Thumb3_end")},
		{TEXT("J_Bip_R_Index3_end"), TEXT("J_Bip_R_Middle3_end"), TEXT("J_Bip_R_Ring3_end"), TEXT("J_Bip_R_Thumb3_end")}
	};

	FVector4 ReadHand(const USkeletalMeshComponent* Performer, const FTransform& Glass, const FName (&Fingers)[4])
	{
		FVector4 Sample(0, 0, 0, 0);
		if (!Performer)
		{
			return Sample;
		}

		for (const FName Finger : Fingers)
		{
			const int32 BoneIndex = Performer->GetBoneIndex(Finger);
			if (BoneIndex == INDEX_NONE)
			{
				continue;
			}

			const FVector Tip = Glass.InverseTransformPosition(Performer->GetBoneTransform(BoneIndex).GetLocation());
			// The 50 x 23 cm laminate has a narrow inactive border. Ignore fingers below the glass.
			if (FMath::Abs(Tip.X) > 24.4 || FMath::Abs(Tip.Y) > 10.9 || Tip.Z < -1.65 || Tip.Z > 8.0)
			{
				continue;
			}

			const double Below = FMath::SmoothStep(-1.65, -.25, Tip.Z);
			const double Near = Below * (1.0 - FMath::SmoothStep(.35, 8.0, Tip.Z));
			const double Press = Below * (1.0 - FMath::SmoothStep(.35, 2.4, Tip.Z));
			if (Near > Sample.Z || (Near == Sample.Z && Press > Sample.W))
			{
				Sample = FVector4(Tip.X, Tip.Y, Near, Press);
			}
		}
		return Sample;
	}
}

ARubyTouchKeyboard::ARubyTouchKeyboard()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ARubyTouchKeyboard::BeginPlay()
{
	Super::BeginPlay();
	if (IsValid(Operator))
	{
		AddTickPrerequisiteComponent(Operator->GetSkeletalMeshComponent());
	}
}

void ARubyTouchKeyboard::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const USkeletalMeshComponent* Performer = IsValid(Operator) ? Operator->GetSkeletalMeshComponent() : nullptr;
	UStaticMeshComponent* Display = GetStaticMeshComponent();
	const bool bUsesJayRig = Performer && Performer->GetBoneIndex(JayPads[0][0]) != INDEX_NONE;
	for (int32 Hand = 0; Hand < UE_ARRAY_COUNT(JayPads); ++Hand)
	{
		Display->SetCustomPrimitiveDataVector4(Hand * 4, ReadHand(Performer, Display->GetComponentTransform(), bUsesJayRig ? JayPads[Hand] : LegacyPads[Hand]));
	}
}
