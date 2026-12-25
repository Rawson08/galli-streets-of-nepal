#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "GalliEditorLibrary.generated.h"

class ALandscape;
class UMaterialInterface;
class UStaticMesh;

/** Editor-only helpers driven from Python (Tools/ue_build_world.py) to build Butwal from butwal_data. */
UCLASS()
class UGalliEditorLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Read-only build-setting verification usable in headless Python. */
	UFUNCTION(BlueprintPure, Category = "Galli|Build")
	static bool UsesFullPrecisionTextureCoordinates(UStaticMesh* Mesh);

	/**
	 * Creates a Landscape in the current editor world from a little-endian uint16 raw file of SizeX*SizeY samples
	 * (index = Y*SizeX + X; landscape local X = north, Y = east). Size must be ComponentCount*SectionsPerComponent*QuadsPerSection+1.
	 */
	UFUNCTION(BlueprintCallable, Category = "Galli|Build")
	static ALandscape* CreateLandscapeFromRaw(const FString& RawPath, int32 SizeX, int32 SizeY, int32 SectionsPerComponent,
		int32 QuadsPerSection, FVector Location, FVector Scale, UMaterialInterface* Material);

	/**
	 * Builds and saves a static mesh asset from a .gmesh file written by Tools/make_meshes.py.
	 * Materials are matched to the file's slot names; unknown slots use FallbackMaterial.
	 * Returns the mesh and its world pivot in cm (spawn the actor there).
	 */
	/**
	 * Spawns instanced-mesh actors from a .ginst file written by Tools/make_vegetation.py:
	 * "GINS" u32 version, u32 count, then count x (f32 x_cm, y_cm, z_cm, yaw_deg, scale, mesh_index).
	 * One actor per (500 m tile, mesh). Returns the number of instances placed.
	 */
	UFUNCTION(BlueprintCallable, Category = "Galli|Build")
	static int32 SpawnInstancesFromFile(const FString& GInstPath, const TArray<UStaticMesh*>& Meshes, const FString& FolderPath,
		float CullDistanceCm, bool bCollision = true);

	UFUNCTION(BlueprintCallable, Category = "Galli|Build")
	static UStaticMesh* CreateStaticMeshFromGMesh(const FString& GMeshPath, const FString& AssetPath,
		const TMap<FName, UMaterialInterface*>& Materials, UMaterialInterface* FallbackMaterial, bool bComplexCollision,
		FVector& OutPivot);
};
