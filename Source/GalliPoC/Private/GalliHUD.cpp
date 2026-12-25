#include "GalliHUD.h"

#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

void AGalliHUD::BeginPlay()
{
	Super::BeginPlay();
	MapTex = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Butwal/UI/T_Minimap.T_Minimap"));

	FString Text;
	if (FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/minimap.json"))))
	{
		TSharedPtr<FJsonObject> O;
		if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), O) && O)
		{
			EastMin = O->GetNumberField(TEXT("east_min"));
			NorthMax = O->GetNumberField(TEXT("north_max"));
			MetresPerPx = O->GetNumberField(TEXT("m_per_px"));
			MapW = (int32)O->GetNumberField(TEXT("width"));
			MapH = (int32)O->GetNumberField(TEXT("height"));
		}
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("GalliPublicReview")))
	{
		Places.Reset();
		UE_LOG(LogTemp, Display, TEXT("GALLIPUBLICREVIEW HUD skipped private place loading; places=%d"), Places.Num());
		return;
	}
	if (FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/teleports.json"))))
	{
		TArray<TSharedPtr<FJsonValue>> Arr;
		if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Arr))
		{
			for (const TSharedPtr<FJsonValue>& V : Arr)
			{
				const TSharedPtr<FJsonObject> P = V->AsObject();
				const FString Id = P->GetStringField(TEXT("id"));
				if (Id.StartsWith(TEXT("qa_")))
				{
					continue;
				}
				const TArray<TSharedPtr<FJsonValue>>& L = P->GetArrayField(TEXT("ue_cm"));
				Places.Add({ P->GetStringField(TEXT("name")), L[1]->AsNumber() / 100.0, L[0]->AsNumber() / 100.0 });
			}
		}
	}
}

void AGalliHUD::DrawHUD()
{
	Super::DrawHUD();
	APlayerController* PC = GetOwningPlayerController();
	if (!PC || !Canvas)
	{
		return;
	}
	// View direction from the camera (works on foot, in vehicles whose camera ignores control rotation, and in fly mode).
	const float Yaw = FRotator::NormalizeAxis(PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraRotation().Yaw : PC->GetControlRotation().Yaw);
	FVector Loc = PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;
	DrawCompass(Yaw);
	if (bShowMap)
	{
		DrawMinimap(Loc, Yaw);
	}
}

void AGalliHUD::DrawCompass(float Yaw)
{
	const float Cx = Canvas->ClipX * 0.5f, Y = 18.f, HalfW = 320.f, Span = 90.f;  // +/-90 deg across the strip
	DrawRect(FLinearColor(0, 0, 0, 0.45f), Cx - HalfW - 10.f, Y - 6.f, 2.f * HalfW + 20.f, 40.f);
	static const TCHAR* Names[] = { TEXT("N"), TEXT("NE"), TEXT("E"), TEXT("SE"), TEXT("S"), TEXT("SW"), TEXT("W"), TEXT("NW") };
	for (int32 H = 0; H < 360; H += 15)
	{
		const float D = FRotator::NormalizeAxis((float)H - Yaw);
		if (FMath::Abs(D) > Span)
		{
			continue;
		}
		const float X = Cx + D / Span * HalfW;
		const bool bCardinal = H % 45 == 0;
		DrawLine(X, Y, X, Y + (bCardinal ? 12.f : 6.f), bCardinal ? FLinearColor::White : FLinearColor(1, 1, 1, 0.6f), 2.f);
		if (bCardinal)
		{
			const FString Lbl = Names[H / 45];
			float W, Hh;
			GetTextSize(Lbl, W, Hh, GEngine->GetMediumFont());
			DrawText(Lbl, H == 0 ? FLinearColor(1.f, 0.3f, 0.2f) : FLinearColor::White, X - W * 0.5f, Y + 13.f, GEngine->GetMediumFont());
		}
	}
	DrawLine(Cx, Y - 6.f, Cx, Y + 34.f, FLinearColor(1.f, 0.85f, 0.2f), 2.f);
	const FString Deg = FString::Printf(TEXT("%03d"), (int32)FMath::RoundToInt(FMath::Fmod(Yaw + 360.f, 360.f)) % 360);
	float W, Hh;
	GetTextSize(Deg, W, Hh, GEngine->GetSmallFont());
	DrawText(Deg, FLinearColor(1.f, 0.85f, 0.2f), Cx - W * 0.5f, Y + 36.f, GEngine->GetSmallFont());
}

void AGalliHUD::DrawMinimap(const FVector& Loc, float Yaw)
{
	if (!MapTex)
	{
		return;
	}
	const float Size = FMath::Min(Canvas->ClipY * 0.32f, 340.f);
	const float X0 = Canvas->ClipX - Size - 24.f, Y0 = Canvas->ClipY - Size - 24.f;
	const double ViewM = bZoomedOut ? 1600.0 : 420.0;  // metres shown across the square
	const double East = Loc.Y / 100.0, North = Loc.X / 100.0;
	const double PxX = (East - EastMin) / MetresPerPx, PxY = (NorthMax - North) / MetresPerPx;
	const double HalfPx = ViewM * 0.5 / MetresPerPx;
	const float U = (float)((PxX - HalfPx) / MapW), V = (float)((PxY - HalfPx) / MapH);
	const float UL = (float)(2.0 * HalfPx / MapW), VL = (float)(2.0 * HalfPx / MapH);
	DrawRect(FLinearColor(0, 0, 0, 0.55f), X0 - 4.f, Y0 - 4.f, Size + 8.f, Size + 8.f);
	DrawTexture(MapTex, X0, Y0, Size, Size, U, V, UL, VL, FLinearColor::White, BLEND_Opaque);

	// place names inside the window
	const double Scale = Size / ViewM;
	for (const FPlace& P : Places)
	{
		const float Px = X0 + Size * 0.5f + (float)((P.East - East) * Scale);
		const float Py = Y0 + Size * 0.5f - (float)((P.North - North) * Scale);
		if (Px < X0 + 4 || Px > X0 + Size - 4 || Py < Y0 + 4 || Py > Y0 + Size - 4)
		{
			continue;
		}
		DrawRect(FLinearColor(0.85f, 0.1f, 0.1f), Px - 3.f, Py - 3.f, 6.f, 6.f);
		DrawText(P.Name, FLinearColor::Black, Px + 6.f, Py - 7.f, GEngine->GetSmallFont());
	}

	// player arrow (screen up = north; UE yaw 0 = north, 90 = east)
	const float Cx = X0 + Size * 0.5f, Cy = Y0 + Size * 0.5f;
	const float R = FMath::DegreesToRadians(Yaw);
	auto Pt = [&](float Fwd, float Side) { return FVector2D(Cx + Fwd * FMath::Sin(R) + Side * FMath::Cos(R), Cy - Fwd * FMath::Cos(R) + Side * FMath::Sin(R)); };
	const FVector2D Tip = Pt(12.f, 0.f), L = Pt(-8.f, -7.f), Rr = Pt(-8.f, 7.f), Back = Pt(-4.f, 0.f);
	const FLinearColor Ac(0.9f, 0.05f, 0.05f);
	DrawLine(Tip.X, Tip.Y, L.X, L.Y, Ac, 3.f);
	DrawLine(Tip.X, Tip.Y, Rr.X, Rr.Y, Ac, 3.f);
	DrawLine(L.X, L.Y, Back.X, Back.Y, Ac, 3.f);
	DrawLine(Rr.X, Rr.Y, Back.X, Back.Y, Ac, 3.f);
	DrawText(TEXT("N"), FLinearColor(0.85f, 0.1f, 0.1f), Cx - 4.f, Y0 + 2.f, GEngine->GetSmallFont());
	DrawText(bZoomedOut ? TEXT("M: zoom in  X: hide") : TEXT("M: zoom out  X: hide"), FLinearColor(0.1f, 0.1f, 0.1f), X0 + 4.f, Y0 + Size - 16.f, GEngine->GetSmallFont());
}
