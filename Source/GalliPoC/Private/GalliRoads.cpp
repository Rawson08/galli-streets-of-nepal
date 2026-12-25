#include "GalliRoads.h"

#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

const FGalliRoads& FGalliRoads::Get()
{
	static FGalliRoads Roads;
	static bool bLoaded = false;
	if (!bLoaded)
	{
		bLoaded = true;
		Roads.Load();
	}
	return Roads;
}

void FGalliRoads::Load()
{
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/road_centrelines.json"))))
	{
		UE_LOG(LogTemp, Warning, TEXT("GALLIROADS Data/road_centrelines.json missing (Tools/make_road_lines.py)"));
		return;
	}
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root)
	{
		return;
	}
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("parts")))
	{
		const TSharedPtr<FJsonObject> O = V->AsObject();
		FPart P;
		P.Id = O->GetStringField(TEXT("id"));
		P.Cls = O->GetStringField(TEXT("cls"));
		P.WidthCm = O->GetNumberField(TEXT("w")) * 100.f;
		const TArray<TSharedPtr<FJsonValue>>& A = O->GetArrayField(TEXT("p"));
		for (int32 i = 0; i + 2 < A.Num(); i += 3)
		{
			// local (east, north, z) m -> UE (north, east, z) cm
			P.P.Add(FVector(A[i + 1]->AsNumber() * 100.0, A[i]->AsNumber() * 100.0, A[i + 2]->AsNumber() * 100.0));
		}
		if (P.P.Num() >= 2)
		{
			Parts.Add(MoveTemp(P));
		}
	}
	UE_LOG(LogTemp, Display, TEXT("GALLIROADS %d road centrelines"), Parts.Num());
}

bool FGalliRoads::Nearest(const FVector& At, float MaxDistCm, const FVector* PreferDir, FGalliRoadHit& Out, float CrossPenaltyCm,
	int32 OnlyPart) const
{
	float Best = TNumericLimits<float>::Max();
	const FVector2D Q(At);
	const FVector2D Pref = PreferDir ? FVector2D(*PreferDir).GetSafeNormal() : FVector2D::ZeroVector;
	for (int32 pi = 0; pi < Parts.Num(); ++pi)
	{
		if (OnlyPart != INDEX_NONE && pi != OnlyPart)
		{
			continue;
		}
		const TArray<FVector>& P = Parts[pi].P;
		for (int32 s = 0; s + 1 < P.Num(); ++s)
		{
			const FVector2D A(P[s]), B(P[s + 1]);
			const FVector2D AB = B - A;
			const float L2 = AB.SizeSquared();
			if (L2 < 1.f)
			{
				continue;
			}
			const float T = FMath::Clamp(FVector2D::DotProduct(Q - A, AB) / L2, 0.f, 1.f);
			const float D = FVector2D::Distance(Q, A + AB * T);
			if (D > MaxDistCm)
			{
				continue;
			}
			// cross streets cost up to 6 m extra: keep to the road being driven at junctions
			const float Score = D + (PreferDir ? (1.f - FMath::Abs(FVector2D::DotProduct(AB / FMath::Sqrt(L2), Pref))) * CrossPenaltyCm : 0.f);
			if (Score < Best)
			{
				Best = Score;
				Out.Part = pi;
				Out.Seg = s;
				Out.T = T;
				Out.Point = FMath::Lerp(P[s], P[s + 1], T);
				Out.Dir = FVector(AB.X, AB.Y, 0.f).GetSafeNormal();
				Out.Dist = D;
				Out.WidthCm = Parts[pi].WidthCm;
			}
		}
	}
	return Best < TNumericLimits<float>::Max();
}

bool FGalliRoads::Continue(int32 Part, bool bAtEnd, const FVector& Dir, int32& OutPart, bool& bOutForward) const
{
	const FVector End = bAtEnd ? Parts[Part].P.Last() : Parts[Part].P[0];
	float BestDot = 0.5f;  // within ~60 deg of the current direction
	bool bFound = false;
	for (int32 pi = 0; pi < Parts.Num(); ++pi)
	{
		if (pi == Part)
		{
			continue;
		}
		const TArray<FVector>& P = Parts[pi].P;
		for (int32 k = 0; k < 2; ++k)
		{
			const bool bStart = k == 0;
			const FVector& E = bStart ? P[0] : P.Last();
			if (FVector::Dist2D(E, End) > 300.f)
			{
				continue;
			}
			const FVector D = bStart ? (P[1] - P[0]) : (P[P.Num() - 2] - P.Last());
			const float Dot = FVector::DotProduct(FVector(D.X, D.Y, 0.f).GetSafeNormal(), Dir);
			if (Dot > BestDot)
			{
				BestDot = Dot;
				OutPart = pi;
				bOutForward = bStart;
				bFound = true;
			}
		}
	}
	return bFound;
}

bool FGalliRoads::AtPartEnd(const FGalliRoadHit& Hit, bool bForward) const
{
	if (!Parts.IsValidIndex(Hit.Part))
	{
		return false;
	}
	const int32 N = Parts[Hit.Part].P.Num();
	return bForward ? (Hit.Seg == N - 2 && Hit.T > 0.999f) : (Hit.Seg == 0 && Hit.T < 0.001f);
}

FVector FGalliRoads::LookAhead(const FGalliRoadHit& Hit, bool bForward, float DistCm, bool& bOutEnd, int32* OutPart,
	bool* bOutPartForward) const
{
	bOutEnd = false;
	if (OutPart) { *OutPart = Hit.Part; }
	if (bOutPartForward) { *bOutPartForward = bForward; }
	if (!Parts.IsValidIndex(Hit.Part))
	{
		bOutEnd = true;
		return Hit.Point;
	}
	int32 Part = Hit.Part;
	FVector Cur = Hit.Point;
	int32 Next = bForward ? Hit.Seg + 1 : Hit.Seg;  // next vertex index
	float Left = DistCm;
	for (int32 Guard = 0; Guard < 64; ++Guard)
	{
		const TArray<FVector>& P = Parts[Part].P;
		while (P.IsValidIndex(Next))
		{
			const float Seg = FVector::Dist2D(Cur, P[Next]);
			if (Seg >= Left)
			{
				if (OutPart) { *OutPart = Part; }
				if (bOutPartForward) { *bOutPartForward = bForward; }
				return Cur + (P[Next] - Cur) * (Left / FMath::Max(Seg, 1.f));
			}
			Left -= Seg;
			Cur = P[Next];
			Next += bForward ? 1 : -1;
		}
		// end of this part: carry on along a connected part heading the same way
		const FVector Dir = bForward ? (P.Last() - P[P.Num() - 2]) : (P[0] - P[1]);
		int32 NewPart = INDEX_NONE;
		bool bNewForward = true;
		if (!Continue(Part, bForward, FVector(Dir.X, Dir.Y, 0.f).GetSafeNormal(), NewPart, bNewForward))
		{
			bOutEnd = true;
			return Cur;
		}
		Part = NewPart;
		bForward = bNewForward;
		Next = bForward ? 0 : Parts[Part].P.Num() - 1;
	}
	bOutEnd = true;
	return Cur;
}
