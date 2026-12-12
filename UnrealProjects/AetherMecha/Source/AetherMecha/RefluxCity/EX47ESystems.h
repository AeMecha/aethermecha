#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EX47ESystems.generated.h"

class ASpotLight;
class APointLight;
class AStaticMeshActor;
class UCanvas;
class UCanvasRenderTarget2D;
class UMaterialInstanceDynamic;
class USpotLightComponent;

USTRUCT(BlueprintType)
struct FEX47ESearchlight
{
    GENERATED_BODY()
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly) TObjectPtr<AStaticMeshActor> Housing;
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly) TObjectPtr<AStaticMeshActor> Yoke;
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly) TObjectPtr<AStaticMeshActor> FogBeam;
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly) TObjectPtr<ASpotLight> Spot;
};

UCLASS()
class AETHERMECHA_API AEX47ESystems : public AActor
{
    GENERATED_BODY()
public:
    AEX47ESystems();
    virtual void OnConstruction(const FTransform& Transform) override;
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(EditInstanceOnly, BlueprintReadOnly, Category="Assemblies") TObjectPtr<AStaticMeshActor> Chassis;
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly, Category="Assemblies") TObjectPtr<AStaticMeshActor> Windshield;
    UPROPERTY(EditInstanceOnly, BlueprintReadOnly, Category="Monitor") TObjectPtr<AStaticMeshActor> MonitorPanel;
    UFUNCTION(BlueprintCallable, Category="Monitor") void SetMonitorAim(float PanDegrees, float TiltDegrees);
    UPROPERTY(EditInstanceOnly, Category="Assemblies") TArray<TObjectPtr<AStaticMeshActor>> Cylinders;
    UPROPERTY(EditInstanceOnly, Category="Assemblies") TArray<TObjectPtr<AStaticMeshActor>> PistonRods;
    UPROPERTY(EditInstanceOnly, Category="Thermal") TArray<TObjectPtr<AStaticMeshActor>> CircuitModules;
    UPROPERTY(EditInstanceOnly, Category="Lighting") TArray<FEX47ESearchlight> Searchlights;
    UPROPERTY(EditInstanceOnly, Category="Lighting") bool bUseSearchlightStops=false;
    UPROPERTY(EditInstanceOnly, Category="Thermal") TArray<TObjectPtr<APointLight>> CircuitAccentLights;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Thermal") FLinearColor FluidColor=FLinearColor(1.f,.168f,.009f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Thermal",meta=(ClampMin="0")) float EmissiveIntensity=3.4f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Thermal") float FlowSpeed=.42f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Thermal",meta=(ClampMin="0",ClampMax="1")) float ThermalLoad=.37f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Thermal") bool bUseSequenceClock=true;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Monitor") bool bPowerOnline=true;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Monitor") bool bHeatRejectionNominal=true;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Monitor") float BatteryCharge=.94f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Monitor") float ThermalReserve=.63f;
    UPROPERTY(Transient, BlueprintReadOnly, Category="Thermal") TObjectPtr<UMaterialInstanceDynamic> CoolantMID;
    UFUNCTION(BlueprintCallable, Category="Thermal") void SetCooling(FLinearColor Color, float Intensity, float MetersPerSecond, float Load, bool UseSequenceClock);
    UFUNCTION(BlueprintCallable, Category="Monitor") void SetReadouts(bool Online, float Charge, float Load, bool RejectionNominal, float Reserve);
    UFUNCTION(BlueprintCallable, Category="Canopy") void SetCanopyOpen(float Fraction);
    UFUNCTION(BlueprintCallable, Category="Canopy") void MoveCanopy(float TargetFraction,float Seconds);
    UFUNCTION(BlueprintCallable, Category="Lighting") void AimSearchlight(int32 Index,float PanDegrees,float ElevationDegrees,float Candelas,float OuterAngle,bool Active);
    UFUNCTION(BlueprintPure, Category="Monitor") TArray<FString> GetReadoutText() const;
private:
    UPROPERTY(Transient) TObjectPtr<UCanvasRenderTarget2D> Screen;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> ScreenMID;
    UPROPERTY() TArray<TObjectPtr<USpotLightComponent>> RoofLamps;
    UFUNCTION() void DrawDisplay(UCanvas* Canvas,int32 Width,int32 Height);
    void BindMaterials();
    void Refresh();
    float HatchFrom=0.f,HatchTo=0.f,HatchElapsed=0.f,HatchDuration=0.f;
};

UCLASS()
class AETHERMECHA_API AEX47EHand : public AActor
{
    GENERATED_BODY()
public:
    AEX47EHand();
    UPROPERTY(EditAnywhere, BlueprintReadOnly) bool bStarboard=false;
    UPROPERTY(EditAnywhere, BlueprintReadOnly) TArray<TObjectPtr<UStaticMesh>> FingerMeshes;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, meta=(ClampMin="0",ClampMax="1")) float Grip=.24f;
    UFUNCTION(BlueprintCallable) void SetGrip(float Fraction);
    virtual void OnConstruction(const FTransform& Transform) override;
private:
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Joints;
};
