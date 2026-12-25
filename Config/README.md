# Config/: Unreal project settings

| File | Key settings |
|---|---|
| `DefaultEngine.ini` | Startup and default map `/Game/Butwal/L_Butwal`; game mode `GalliGameMode`; Lumen GI and reflections; virtual shadow maps; virtual textures; DX12. **`r.RayTracing=False` and `r.Lumen.HardwareRayTracing=False`: keep these off.** With hardware ray tracing on, a compute pass page-faults the GPU on this scene. `Tools/_env.sh` refuses to build if this line is missing |
| `DefaultGame.ini` | Project name |
| `DefaultInput.ini` | Enhanced Input classes. The actual key mappings live in the template input assets (`Content/Input`) and in `GalliPlayerController` |
| `DefaultEditor.ini` | Preview-scene profiles (editor only) |

## Machine-specific values: don't commit them
The editor sometimes writes per-machine tokens or paths into these files. For example, `[/Script/AndroidFileServerEditor.AndroidFileServerRuntimeSettings] SecurityToken=` is shipped **empty**. If the editor fills it in, revert that line before committing. Put personal overrides in `Config/UserEngine.ini` or `Config/UserEditor.ini`; both are git-ignored.
