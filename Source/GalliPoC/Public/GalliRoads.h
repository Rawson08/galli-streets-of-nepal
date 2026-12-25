#pragma once

#include "CoreMinimal.h"

/** A point on a road centreline (UE cm) with the local road direction. */
struct FGalliRoadHit
{
	int32 Part = INDEX_NONE;
	int32 Seg = 0;        // segment index: points Seg .. Seg+1
	float T = 0.f;        // 0..1 along the segment
	FVector Point = FVector::ZeroVector;
	FVector Dir = FVector::ForwardVector; // unit, horizontal, toward increasing point index
	float Dist = 0.f;     // 2D distance from the query (cm)
	float WidthCm = 0.f;
};

/**
 * Drivable road centrelines from Data/road_centrelines.json (Tools/make_road_lines.py): local metres (east, north, z)
 * converted to UE cm (x = north, y = east). Used to align C-spawned cars with the road and by the -GalliDriveTest driver.
 */
class FGalliRoads
{
public:
	static const FGalliRoads& Get();
	bool IsValid() const { return Parts.Num() > 0; }

	/** Nearest centreline point within MaxDistCm (2D). With PreferDir, segments crossing it are penalised (stay on the
	 * road you are on at junctions). */
	bool Nearest(const FVector& At, float MaxDistCm, const FVector* PreferDir, FGalliRoadHit& Out, float CrossPenaltyCm = 600.f,
		int32 OnlyPart = INDEX_NONE) const;

	/** Walk DistCm along the centreline from Hit (forward = toward increasing index), continuing onto a part that starts
	 * or ends within 3 m and keeps the direction. Returns the point; bOutEnd when the route ran out. */
	FVector LookAhead(const FGalliRoadHit& Hit, bool bForward, float DistCm, bool& bOutEnd, int32* OutPart = nullptr,
		bool* bOutPartForward = nullptr) const;
	/** True when Hit sits on the first / last vertex of its part (clamped there). */
	bool AtPartEnd(const FGalliRoadHit& Hit, bool bForward) const;

private:
	struct FPart
	{
		FString Id;
		FString Cls;
		float WidthCm = 0.f;
		TArray<FVector> P;
	};
	TArray<FPart> Parts;
	void Load();
	bool Continue(int32 Part, bool bAtEnd, const FVector& Dir, int32& OutPart, bool& bOutForward) const;
};
