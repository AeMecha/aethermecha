#include "EX47ESystems.h"
#include "Components/SpotLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/PointLight.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/CanvasRenderTarget2D.h"
#include "Engine/Engine.h"
#include "Engine/SpotLight.h"
#include "Engine/StaticMeshActor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"

AEX47ESystems::AEX47ESystems()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("PelvicTrunnion")));
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=false;
    for(int32 Side : {-1,1})
    {
        auto* Lamp=CreateDefaultSubobject<USpotLightComponent>(Side<0?TEXT("PortRoofHeadlight"):TEXT("StarboardRoofHeadlight"));
        Lamp->SetupAttachment(RootComponent);
        Lamp->SetRelativeLocation(FVector(Side*31.,-26.5,184.2));
        Lamp->SetRelativeRotation(FRotator(-9.,-90.,0.));
        Lamp->IntensityUnits=ELightUnits::Candelas;
        Lamp->SetIntensity(94.f);
        Lamp->SetLightColor(FLinearColor(1,.95,.85));
        Lamp->SetInnerConeAngle(12.f);Lamp->SetOuterConeAngle(30.f);
        Lamp->SetAttenuationRadius(720.f);Lamp->SetVolumetricScatteringIntensity(.38f);
        RoofLamps.Add(Lamp);
    }
}

void AEX47ESystems::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    if(GetWorld() && GetWorld()->IsGameWorld()){BindMaterials();Refresh();}
}

void AEX47ESystems::BeginPlay()
{
    Super::BeginPlay();
    BindMaterials();
    if(FApp::CanEverRender() && ScreenMID)
    {
        Screen=UCanvasRenderTarget2D::CreateCanvasRenderTarget2D(this,UCanvasRenderTarget2D::StaticClass(),1024,640);
        if(Screen)
        {
            Screen->ClearColor=FLinearColor(.010f,.007f,.005f,1.f);
            Screen->OnCanvasRenderTargetUpdate.AddDynamic(this,&AEX47ESystems::DrawDisplay);
            ScreenMID->SetTextureParameterValue(TEXT("Readout"),Screen);
        }
    }
    Refresh();
}
void AEX47ESystems::BindMaterials()
{
    for(AStaticMeshActor* Module : CircuitModules)
    {
        if(!Module)continue;
        auto* Mesh=Module->GetStaticMeshComponent();
        const int32 Slot=Mesh->GetMaterialIndex(TEXT("Coolant"));
        if(Slot==INDEX_NONE)continue;
        if(!CoolantMID)CoolantMID=UMaterialInstanceDynamic::Create(Mesh->GetStaticMesh()->GetMaterial(Slot),this);
        if(CoolantMID)Mesh->SetMaterial(Slot,CoolantMID);
    }
    AStaticMeshActor* DisplayActor = MonitorPanel ? MonitorPanel.Get() : Chassis.Get();
    if(DisplayActor)
    {
        auto* Mesh=DisplayActor->GetStaticMeshComponent();
        int32 Slot=Mesh->GetMaterialIndex(TEXT("Display"));
        if(Slot!=INDEX_NONE && !ScreenMID)
            ScreenMID=Mesh->CreateDynamicMaterialInstance(Slot,Mesh->GetStaticMesh()->GetMaterial(Slot));
    }
}
void AEX47ESystems::SetMonitorAim(float PanDegrees, float TiltDegrees)
{
    if (MonitorPanel)
    {
        MonitorPanel->GetRootComponent()->SetRelativeRotation(FRotator(0.f, FMath::Clamp(PanDegrees, -15.f, 15.f), FMath::Clamp(TiltDegrees, -10.f, 10.f)));
    }
}
void AEX47ESystems::Refresh()
{
    if(CoolantMID)
    {
        CoolantMID->SetVectorParameterValue(TEXT("FluidColor"),FluidColor);
        CoolantMID->SetScalarParameterValue(TEXT("EmissiveIntensity"),EmissiveIntensity);
        CoolantMID->SetScalarParameterValue(TEXT("FlowSpeed"),FlowSpeed);
        CoolantMID->SetScalarParameterValue(TEXT("ThermalLoad"),ThermalLoad);
        CoolantMID->SetScalarParameterValue(TEXT("SequenceClock"),bUseSequenceClock?1.f:0.f);
    }
    for (APointLight* Light : CircuitAccentLights)
    {
        if (!Light) continue;
        UPointLightComponent* Spill = CastChecked<UPointLightComponent>(Light->GetLightComponent());
        Spill->SetLightColor(FluidColor);
        Spill->SetIntensity(0.14f * EmissiveIntensity * (0.72f + 0.75f * ThermalLoad));
    }
    if(Screen)Screen->UpdateResource();
}
void AEX47ESystems::SetCooling(FLinearColor Color,float Intensity,float MetersPerSecond,float Load,bool UseSequenceClock)
{
    FluidColor=Color;EmissiveIntensity=FMath::Max(0.f,Intensity);FlowSpeed=MetersPerSecond;
    ThermalLoad=FMath::Clamp(Load,0.f,1.f);bUseSequenceClock=UseSequenceClock;Refresh();
}
void AEX47ESystems::SetReadouts(bool Online,float Charge,float Load,bool Nominal,float Reserve)
{
    bPowerOnline=Online;BatteryCharge=FMath::Clamp(Charge,0.f,1.f);ThermalLoad=FMath::Clamp(Load,0.f,1.f);
    bHeatRejectionNominal=Nominal;ThermalReserve=FMath::Clamp(Reserve,0.f,1.f);Refresh();
}
TArray<FString> AEX47ESystems::GetReadoutText() const
{
    auto Percent=[](float V){return FString::Printf(TEXT("%d%%"),FMath::RoundToInt(V*100));};
    return {bPowerOnline?TEXT("ONLINE"):TEXT("OFFLINE"),Percent(BatteryCharge),Percent(ThermalLoad),
            bHeatRejectionNominal?TEXT("NOMINAL"):TEXT("CHECK"),Percent(ThermalReserve)};
}
void AEX47ESystems::DrawDisplay(UCanvas* Canvas,int32 Width,int32 Height)
{
    if(!Canvas || !GEngine)return;
    UFont* Font=GEngine->GetMediumFont();
    const FLinearColor Ink(1,.35,.042);
    auto Text=[&](const FString& String,float X,float Y,float Size){
        Canvas->K2_DrawText(Font,String,FVector2D(X,Y),FVector2D(Size),Ink,1.f,FLinearColor::Transparent,FVector2D::ZeroVector);
    };
    Text(TEXT("EX-47E   /   THERMAL CONTROL"),49,43,2.15f);
    Canvas->K2_DrawLine(FVector2D(49,102),FVector2D(968,102),3,Ink);
    const TCHAR* Labels[]={TEXT("POWER SYSTEM"),TEXT("BATTERY CHARGE"),TEXT("THERMAL LOAD"),TEXT("HEAT REJECTION"),TEXT("THERMAL RESERVE")};
    const auto Values=GetReadoutText();
    for(int32 I=0;I<5;++I){Text(Labels[I],49,142+I*89,2.f);Text(Values[I],682,142+I*89,2.f);}
}
void AEX47ESystems::SetCanopyOpen(float Fraction)
{
    if(!Chassis || !Windshield)return;
    const auto Cab=Chassis->GetActorTransform();
    const FQuat Swing=FRotator(0,0,97*FMath::Clamp(Fraction,0.f,1.f)).Quaternion();
    const FVector Pivot(0,-36,164);
    Windshield->SetActorLocationAndRotation(Cab.TransformPosition(Pivot),Cab.GetRotation()*Swing);
    for(int32 I=0;I<2;++I)
    {
        double X=I?67.5:-67.5;
        const FVector Base(X,-52,59.5);
        const double V=.27;
        const FVector Moving=Pivot+Swing.RotateVector(FVector(X,100*(-.04-.38*V-.11*FMath::Sin(PI*V)),100*(-1.02*V+.045*V)));
        const FVector Delta=Moving-Base;
        auto SetRam=[&](AStaticMeshActor* Part,const FVector& Pin,const FVector& Axis){
            if(!Part)return;
            const double Roll=-FMath::RadiansToDegrees(FMath::Atan2(Axis.Y,-Axis.Z));
            Part->SetActorLocationAndRotation(Cab.TransformPosition(Pin),Cab.GetRotation()*FRotator(0,0,Roll).Quaternion());
        };
        if(Cylinders.IsValidIndex(I))SetRam(Cylinders[I],Base,Delta);
        if(PistonRods.IsValidIndex(I))SetRam(PistonRods[I],Moving,-Delta);
    }
}
void AEX47ESystems::MoveCanopy(float Target,float Seconds)
{
    if(!Chassis || !Windshield)return;
    const FQuat Relative=Chassis->GetActorQuat().Inverse()*Windshield->GetActorQuat();
    HatchFrom=FMath::Clamp(float(FMath::RadiansToDegrees(2.*FMath::Atan2(-Relative.X,Relative.W)))/97.f,0.f,1.f);
    HatchTo=FMath::Clamp(Target,0.f,1.f);HatchElapsed=0;HatchDuration=FMath::Max(.01f,Seconds);SetActorTickEnabled(true);
}
void AEX47ESystems::Tick(float Delta)
{
    Super::Tick(Delta);HatchElapsed+=Delta;
    float T=FMath::Clamp(HatchElapsed/HatchDuration,0.f,1.f);
    SetCanopyOpen(FMath::Lerp(HatchFrom,HatchTo,T*T*(3-2*T)));
    if(T>=1.f)SetActorTickEnabled(false);
}
void AEX47ESystems::AimSearchlight(int32 Index,float Pan,float Elevation,float Candela,float Cone,bool Active)
{
    if(!Chassis || !Searchlights.IsValidIndex(Index))return;
    const auto& Light=Searchlights[Index];
    if(!Light.Spot || !Light.Housing)return;
    if (bUseSearchlightStops)
    {
        Pan = FMath::Clamp(Pan, -35.f, 35.f);
        Elevation = FMath::Clamp(Elevation, -50.f, 20.f);
    }
    const FQuat Cab=Chassis->GetActorQuat();
    const FQuat Frame=Cab*FRotator(0,Pan,0).Quaternion()*FRotator(0,0,Elevation).Quaternion();
    Light.Housing->SetActorRotation(Frame);
    if(Light.Yoke)Light.Yoke->SetActorRotation(Cab*FRotator(0,Pan,0).Quaternion());
    const FVector Forward=Frame.RotateVector(FVector(0,-1,0));
    const FVector Source=Light.Housing->GetActorLocation()+Forward*13.5;
    Light.Spot->SetActorLocationAndRotation(Source,Forward.Rotation());
    auto* Spot=CastChecked<USpotLightComponent>(Light.Spot->GetLightComponent());
    Spot->SetVisibility(Active);Spot->SetIntensity(FMath::Max(0.f,Candela));
    Cone=FMath::Clamp(Cone,2.f,78.f);Spot->SetInnerConeAngle(.52f*Cone);Spot->SetOuterConeAngle(Cone);
    if(Light.FogBeam)
    {
        Light.FogBeam->SetActorLocationAndRotation(Source,Frame*FRotator(0,0,-90).Quaternion());
        Light.FogBeam->SetActorHiddenInGame(!Active || Candela<=0);
    }
}
AEX47EHand::AEX47EHand()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("WristCoupler")));
    for(int32 I=0;I<15;++I)
    {
        auto* C=CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Digit%d_Link%d"),I/3,I%3));
        C->SetupAttachment(I%3?static_cast<USceneComponent*>(Joints.Last()):RootComponent.Get());
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);Joints.Add(C);
    }
}
void AEX47EHand::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    for(int32 I=0;I<Joints.Num();++I)if(FingerMeshes.IsValidIndex(I%3))Joints[I]->SetStaticMesh(FingerMeshes[I%3]);
    SetGrip(Grip);
}
void AEX47EHand::SetGrip(float Fraction)
{
    Grip=FMath::Clamp(Fraction,0.f,1.f);const float S=bStarboard?1.f:-1.f;
    for(int32 I=0;I<Joints.Num();++I)
    {
        const int32 Digit=I/3,Segment=I%3;
        const float Size=Digit==4?1.13f:1.f-.09f*FMath::Abs(Digit-1);
        auto* Joint=Joints[I].Get();
        FVector P(0,0,Segment==1?-10.8:-9.2);
        if(Segment==0){P=Digit==4?FVector(-S*5,-14,-9):FVector(-S,(-1.5+Digit)*7.4,-19.4);Joint->SetRelativeScale3D(FVector(Size));}
        Joint->SetRelativeLocation(P);
        const float Bend=(Segment==0?8.f:19.f)+(Segment==0?36.f:54.f)*Grip;
        Joint->SetRelativeRotation(FRotator(-S*(Digit==4 && Segment==0?37.f:Bend),Digit==4 && Segment==0?S*46.f:0.f,0.f));
    }
}
