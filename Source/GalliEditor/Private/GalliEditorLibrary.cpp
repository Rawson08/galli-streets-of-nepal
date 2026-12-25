#include "GalliEditorLibrary.h"

#include "Editor.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "LandscapeImportHelper.h"
#include "Engine/StaticMesh.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "PhysicsEngine/BodySetup.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Misc/FileHelper.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"

DEFINE_LOG_CATEGORY_STATIC(LogGalliBuild, Log, All);

ALandscape* UGalliEditorLibrary::CreateLandscapeFromRaw(const FString& RawPath, int32 SizeX, int32 SizeY, int32 SectionsPerComponent,
	int32 QuadsPerSection, FVector Location, FVector Scale, UMaterialInterface* Material)
{
	UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
	if (!World)
	{
		UE_LOG(LogGalliBuild, Error, TEXT("No editor world"));
		return nullptr;
	}

	const int32 QuadsPerComponent = SectionsPerComponent * QuadsPerSection;
	if ((SizeX - 1) % QuadsPerComponent != 0 || (SizeY - 1) % QuadsPerComponent != 0)
	{
		UE_LOG(LogGalliBuild, Error, TEXT("Size %dx%d is not a whole number of %d-quad components"), SizeX, SizeY, QuadsPerComponent);
		return nullptr;
	}

	TArray<uint8> Bytes;
	if (!FFileHelper::LoadFileToArray(Bytes, *RawPath) || Bytes.Num() != SizeX * SizeY * 2)
	{
		UE_LOG(LogGalliBuild, Error, TEXT("Could not read %s or wrong size (%d bytes, want %d)"), *RawPath, Bytes.Num(), SizeX * SizeY * 2);
		return nullptr;
	}
	TArray<uint16> Heights;
	Heights.SetNumUninitialized(SizeX * SizeY);
	FMemory::Memcpy(Heights.GetData(), Bytes.GetData(), Bytes.Num());

	TMap<FGuid, TArray<uint16>> HeightDataPerLayers;
	HeightDataPerLayers.Add(FGuid(), MoveTemp(Heights));
	TMap<FGuid, TArray<FLandscapeImportLayerInfo>> MaterialLayerDataPerLayers;
	MaterialLayerDataPerLayers.Add(FGuid(), TArray<FLandscapeImportLayerInfo>());

	ALandscape* Landscape = World->SpawnActor<ALandscape>(Location, FRotator::ZeroRotator);
	Landscape->LandscapeMaterial = Material;
	Landscape->SetActorRelativeScale3D(Scale);
	Landscape->StaticLightingLOD = FMath::DivideAndRoundUp(FMath::CeilLogTwo((SizeX * SizeY) / (2048 * 2048) + 1), (uint32)2);
	Landscape->Import(FGuid::NewGuid(), 0, 0, SizeX - 1, SizeY - 1, SectionsPerComponent, QuadsPerSection, HeightDataPerLayers,
		*RawPath, MaterialLayerDataPerLayers, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());
	Landscape->SetActorLabel(TEXT("Butwal_Landscape"));

	if (ULandscapeInfo* Info = Landscape->GetLandscapeInfo())
	{
		Info->UpdateLayerInfoMap(Landscape);
	}
	UE_LOG(LogGalliBuild, Display, TEXT("Landscape %dx%d created at %s scale %s"), SizeX, SizeY, *Location.ToString(), *Scale.ToString());
	return Landscape;
}

int32 UGalliEditorLibrary::SpawnInstancesFromFile(const FString& GInstPath, const TArray<UStaticMesh*>& Meshes, const FString& FolderPath,
	float CullDistanceCm, bool bCollision)
{
	UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
	TArray<uint8> Data;
	if (!World || !FFileHelper::LoadFileToArray(Data, *GInstPath) || Data.Num() < 12)
	{
		UE_LOG(LogGalliBuild, Error, TEXT("Cannot read %s"), *GInstPath);
		return 0;
	}
	const uint32* Head = reinterpret_cast<const uint32*>(Data.GetData());
	const uint32 Count = Head[2];
	if (Head[0] != 0x534E4947 /* "GINS" */ || Head[1] != 1 || Data.Num() != 12 + (int64)Count * 6 * sizeof(float))
	{
		UE_LOG(LogGalliBuild, Error, TEXT("%s is not a valid .ginst v1"), *GInstPath);
		return 0;
	}
	const float* F = reinterpret_cast<const float*>(Data.GetData() + 12);

	// Group by (tile, mesh) so each actor is a compact, cullable cluster.
	TMap<FIntVector, TArray<FTransform>> Groups;
	for (uint32 i = 0; i < Count; ++i)
	{
		const float* R = F + i * 6;
		const int32 MeshIdx = FMath::RoundToInt(R[5]);
		if (!Meshes.IsValidIndex(MeshIdx) || !Meshes[MeshIdx])
		{
			continue;
		}
		const FIntVector Key(FMath::FloorToInt(R[0] / 50000.f), FMath::FloorToInt(R[1] / 50000.f), MeshIdx);
		Groups.FindOrAdd(Key).Add(FTransform(FRotator(0.f, R[3], 0.f), FVector(R[0], R[1], R[2]), FVector(R[4])));
	}

	int32 Placed = 0;
	for (TPair<FIntVector, TArray<FTransform>>& G : Groups)
	{
		const FVector Origin = G.Value[0].GetLocation();
		AActor* Actor = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform(Origin));
		UInstancedStaticMeshComponent* ISM = NewObject<UInstancedStaticMeshComponent>(Actor, TEXT("Trees"));
		ISM->SetMobility(EComponentMobility::Static);
		Actor->SetRootComponent(ISM);
		ISM->SetWorldLocation(Origin);
		ISM->SetStaticMesh(Meshes[G.Key.Z]);
		ISM->SetCullDistances(0, (int32)CullDistanceCm);
		if (!bCollision)
		{
			// Decorative instances (facade parts, rooftop tanks): no per-instance physics bodies. With ~2 M part
			// instances, collision bodies were a large share of the -game memory (an OOM crash 2026-10-15).
			ISM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			ISM->SetGenerateOverlapEvents(false);
		}
		ISM->RegisterComponent();
		Actor->AddInstanceComponent(ISM);
		for (FTransform& T : G.Value)
		{
			T.SetLocation(T.GetLocation() - Origin);
		}
		ISM->AddInstances(G.Value, false, false, false);
		Actor->SetActorLabel(FString::Printf(TEXT("Veg_%d_%d_%d"), G.Key.X, G.Key.Y, G.Key.Z));
		Actor->SetFolderPath(FName(*FolderPath));
		Placed += G.Value.Num();
	}
	UE_LOG(LogGalliBuild, Display, TEXT("Placed %d instances in %d actors"), Placed, Groups.Num());
	return Placed;
}

namespace
{
	// .gmesh v1, little-endian, written by Tools/make_meshes.py:
	// "GMSH" u32 version, u32 numVerts, u32 numTris, u32 numMats, f64 pivot[3] (cm)
	// numMats x (u16 len, utf8 name)
	// numVerts x (f32 pos[3] cm relative to pivot, f32 normal[3], f32 uv[2], u8 rgba[4])
	// numTris x u32 idx[3], then numTris x u16 matId
	struct FReader
	{
		const TArray<uint8>& Data;
		int64 Pos = 0;
		bool bOk = true;
		template <typename T> T Get()
		{
			T V{};
			if (Pos + (int64)sizeof(T) > Data.Num()) { bOk = false; return V; }
			FMemory::Memcpy(&V, Data.GetData() + Pos, sizeof(T));
			Pos += sizeof(T);
			return V;
		}
	};
}

UStaticMesh* UGalliEditorLibrary::CreateStaticMeshFromGMesh(const FString& GMeshPath, const FString& AssetPath,
	const TMap<FName, UMaterialInterface*>& Materials, UMaterialInterface* FallbackMaterial, bool bComplexCollision,
	FVector& OutPivot)
{
	TArray<uint8> Data;
	if (!FFileHelper::LoadFileToArray(Data, *GMeshPath))
	{
		UE_LOG(LogGalliBuild, Error, TEXT("Cannot read %s"), *GMeshPath);
		return nullptr;
	}
	FReader R{Data};
	const uint32 Magic = R.Get<uint32>();
	const uint32 Version = R.Get<uint32>();
	const uint32 NumVerts = R.Get<uint32>();
	const uint32 NumTris = R.Get<uint32>();
	const uint32 NumMats = R.Get<uint32>();
	OutPivot.X = R.Get<double>();
	OutPivot.Y = R.Get<double>();
	OutPivot.Z = R.Get<double>();
	if (Magic != 0x48534D47 /* "GMSH" */ || Version != 1 || NumVerts == 0 || NumTris == 0)
	{
		UE_LOG(LogGalliBuild, Error, TEXT("%s is not a valid .gmesh v1"), *GMeshPath);
		return nullptr;
	}

	TArray<FName> SlotNames;
	for (uint32 i = 0; i < NumMats; ++i)
	{
		const uint16 Len = R.Get<uint16>();
		FUTF8ToTCHAR Conv(reinterpret_cast<const ANSICHAR*>(Data.GetData() + R.Pos), Len);
		SlotNames.Add(FName(FString(Conv.Length(), Conv.Get())));
		R.Pos += Len;
	}

	FMeshDescription MD;
	FStaticMeshAttributes Attr(MD);
	Attr.Register();
	TVertexAttributesRef<FVector3f> Positions = Attr.GetVertexPositions();
	TVertexInstanceAttributesRef<FVector3f> Normals = Attr.GetVertexInstanceNormals();
	TVertexInstanceAttributesRef<FVector2f> UVs = Attr.GetVertexInstanceUVs();
	TVertexInstanceAttributesRef<FVector4f> Colors = Attr.GetVertexInstanceColors();
	TPolygonGroupAttributesRef<FName> GroupNames = Attr.GetPolygonGroupMaterialSlotNames();

	MD.ReserveNewVertices(NumVerts);
	MD.ReserveNewVertexInstances(NumVerts);
	MD.ReserveNewTriangles(NumTris);
	TArray<FVertexInstanceID> Instances;
	Instances.SetNumUninitialized(NumVerts);
	for (uint32 i = 0; i < NumVerts; ++i)
	{
		const float Px = R.Get<float>(), Py = R.Get<float>(), Pz = R.Get<float>();
		const float Nx = R.Get<float>(), Ny = R.Get<float>(), Nz = R.Get<float>();
		const float U = R.Get<float>(), V = R.Get<float>();
		const uint8 Cr = R.Get<uint8>(), Cg = R.Get<uint8>(), Cb = R.Get<uint8>(), Ca = R.Get<uint8>();
		const FVertexID Vid = MD.CreateVertex();
		Positions[Vid] = FVector3f(Px, Py, Pz);
		const FVertexInstanceID Iid = MD.CreateVertexInstance(Vid);
		Normals[Iid] = FVector3f(Nx, Ny, Nz);
		UVs[Iid] = FVector2f(U, V);
		Colors[Iid] = FVector4f(FLinearColor(FColor(Cr, Cg, Cb, Ca)));
		Instances[i] = Iid;
	}

	TArray<FPolygonGroupID> Groups;
	for (const FName& Slot : SlotNames)
	{
		const FPolygonGroupID G = MD.CreatePolygonGroup();
		GroupNames[G] = Slot;
		Groups.Add(G);
	}
	TArray<uint32> Idx;
	Idx.SetNumUninitialized(NumTris * 3);
	for (uint32 i = 0; i < NumTris * 3; ++i)
	{
		Idx[i] = R.Get<uint32>();
	}
	for (uint32 t = 0; t < NumTris; ++t)
	{
		const uint16 M = R.Get<uint16>();
		if (!R.bOk || M >= (uint32)Groups.Num() || Idx[t * 3] >= NumVerts || Idx[t * 3 + 1] >= NumVerts || Idx[t * 3 + 2] >= NumVerts)
		{
			UE_LOG(LogGalliBuild, Error, TEXT("%s: bad triangle %u"), *GMeshPath, t);
			return nullptr;
		}
		MD.CreateTriangle(Groups[M], { Instances[Idx[t * 3]], Instances[Idx[t * 3 + 1]], Instances[Idx[t * 3 + 2]] });
	}

	const FString PackageName = FPackageName::ObjectPathToPackageName(AssetPath);
	const FString AssetName = FPackageName::GetShortName(PackageName);
	UPackage* Package = CreatePackage(*PackageName);
	Package->FullyLoad();
	UStaticMesh* Mesh = NewObject<UStaticMesh>(Package, *AssetName, RF_Public | RF_Standalone);

	FStaticMeshSourceModel& Source = Mesh->AddSourceModel();
	Source.BuildSettings.bRecomputeNormals = false;
	Source.BuildSettings.bRecomputeTangents = true;
	// Local/world-scaled UVs can be large; half-floats collapse small road/paver triangles.
	Source.BuildSettings.bUseFullPrecisionUVs = true;
	Source.BuildSettings.bGenerateLightmapUVs = false;
	Source.BuildSettings.bUseMikkTSpace = true;
	Mesh->CreateMeshDescription(0, MoveTemp(MD));
	Mesh->CommitMeshDescription(0);

	TArray<FStaticMaterial> StaticMaterials;
	for (const FName& Slot : SlotNames)
	{
		UMaterialInterface* const* Found = Materials.Find(Slot);
		StaticMaterials.Add(FStaticMaterial(Found ? *Found : FallbackMaterial, Slot, Slot));
	}
	Mesh->SetStaticMaterials(StaticMaterials);

	Mesh->CreateBodySetup();
	Mesh->GetBodySetup()->CollisionTraceFlag = bComplexCollision ? CTF_UseComplexAsSimple : CTF_UseDefault;
	Mesh->Build(true);
	Mesh->PostEditChange();
	Mesh->MarkPackageDirty();
	FAssetRegistryModule::AssetCreated(Mesh);

	const FString FileName = FPackageName::LongPackageNameToFilename(PackageName, FPackageName::GetAssetPackageExtension());
	FSavePackageArgs SaveArgs;
	SaveArgs.TopLevelFlags = RF_Public | RF_Standalone;
	if (!UPackage::SavePackage(Package, Mesh, *FileName, SaveArgs))
	{
		UE_LOG(LogGalliBuild, Error, TEXT("Failed to save %s"), *FileName);
	}
	return Mesh;
}

bool UGalliEditorLibrary::UsesFullPrecisionTextureCoordinates(UStaticMesh* Mesh)
{
    return Mesh && Mesh->GetNumSourceModels() > 0 && Mesh->GetSourceModel(0).BuildSettings.bUseFullPrecisionUVs;
}
