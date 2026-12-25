# GalliPoC: runtime module

| File (Public/ + Private/) | Class | Responsibility |
|---|---|---|
| `GalliGameMode` | `AGalliGameMode` | Uses the template third-person character with `AGalliPlayerController` and `AGalliHUD` |
| `GalliPlayerController` | `AGalliPlayerController` | Enhanced Input. Walk, get in and out of cars and bikes (F), call a car (C, Shift+C), horn (G), free-fly camera (V), teleports (1-9/0, T), map (M/X), help (H). Swaps parked instanced vehicles for drivable pawns. Engine audio. `-GalliTour` screenshot and fps tours |
| `GalliVehicle` | `AGalliVehicle`, `UGalliWheelFront/Rear` | Chaos wheeled vehicles built at runtime from `Data/vehicles_drivable.json` (body plus per-wheel meshes, radius and offsets per vehicle). Bikes use hidden stabiliser wheels |
| `GalliHUD` | `AGalliHUD` | Minimap from `Data/minimap.png` and `minimap.json`, place labels, help overlay |
| `GalliRoads` | `FGalliRoads` | Loads `Data/road_centrelines.json`. Finds the nearest road point and direction, and walks along a centreline (used for car alignment and the drive test) |
| `GalliPedestrianPilot` | `AGalliPilotController`, `AGalliPilotPedestrian`, `AGalliPilotNavBounds`, `AGalliPilotNullArea` | Detour-crowd pedestrians on a runtime navmesh, with route restart and pause, and safe idle on failure |
| `GalliDriveTest.cpp` | (part of the controller) | `-GalliDriveTest=a,b,...`: drive and walk 60 m from QA stops, logging stuck, tilt, airborne and hits to `Saved/Tour/<stamp>/drive.txt` |
| `GalliVehicleTest.cpp` | (part of the controller) | `-GalliVehicleTest=stop`: full-throttle test of every drivable spec, plus the F and C play paths, logged to `Saved/Tour/<stamp>/vehicles.txt` |
| `GalliCyclePackagedQA.cpp` | (tickable) | `-GalliCycleQALog=<Saved/QA/...json>`: smoke check in a packaged build |
| `GalliDanavPackagedQA.cpp` | (tickable) | `-GalliDanavQALog=<Saved/QA/...json>`: acceptance check around the Danav area in a packaged build |

QA output paths must be inside `Saved/QA/`. The switches refuse any other folder.

Dependencies (`GalliPoC.Build.cs`): Core, CoreUObject, Engine, InputCore, EnhancedInput, Json, ChaosVehicles, AudioMixer, PhysicsCore, Chaos, AIModule, NavigationSystem.
