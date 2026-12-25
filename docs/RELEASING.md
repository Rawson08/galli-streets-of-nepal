# Releasing (maintainers)

This page is about the PC version. Nothing of it is released yet. The browser game needs no release: its files are in `web/public`.

A GitHub Release carries two kinds of downloads:
1. **The playable build:** `Galli_Playable_vNNN_Windows.zip`, for players.
2. **The data pack:** `Galli_DataPack_part*.zip` plus `Galli_DataPack_manifest.json`, for contributors (`scripts/setup_content.py datapack`).

GitHub's limit is 2 GB per release asset. `make_data_pack.py` splits the pack at 1.9 GB by default.

## 1. Build the playable zip
Package a Shipping build (see [GETTING_STARTED.md](GETTING_STARTED.md#5-packaging-a-playable-build)). The runtime reads a few loose files from `<build>/GalliPoC/Data/`, so copy these from `Data/`: `minimap.png`, `minimap.json`, `road_centrelines.json`, `vehicles_config.json` and `vehicles_drivable.json`. Then add a `Start_Galli_*.cmd` and zip the `Windows/` folder. Before uploading, check that it contains:
- no `Data/private` or any other private file: `7z l <zip> | findstr /i "private home token"`
- `NOTICES.txt` plus the credits from `CREDITS.md`
- **private places:** a public build may show the exterior of a private house, with no interior geometry, no address plate, no teleport, and no asset, actor or folder name that identifies it. The full model stays in the maintainer's private build only
- a credits screen or `CREDITS.md` next to the game: CC BY and OpenStreetMap require visible attribution
- no Windows user name in cooked paths: search `Manifest_UFSFiles_Win64.txt`
- only the assets you intend to ship. NonCommercial vehicles are excluded unless `include_personal` was turned on.

## 2. Build the data pack
```powershell
python scripts\make_data_pack.py --extra-map-data <folder with the big map_data files> --out .downloads\pack_out
```
The script prints the SHA-256 of each part. Put those hashes in the release notes.

## 3. Publish
```powershell
gh release create vNNN --title "Galli vNNN" --notes-file <notes.md> `
  Galli_Playable_vNNN_Windows.zip `
  .downloads\pack_out\Galli_DataPack_part1.zip .downloads\pack_out\Galli_DataPack_part2.zip `
  .downloads\pack_out\Galli_DataPack_manifest.json
```
`setup_content.py` downloads from `releases/latest/download/...`, so the newest release must always carry a data pack.

## Checklist before any public release
- [ ] `git ls-files | findstr /i "token llm_config private home_place"` returns nothing
- [ ] Secret scan of the full history is clean: `gitleaks detect` or `git log -p | findstr /i "api_key token="`
- [ ] CREDITS.md is up to date for every new third-party asset
- [ ] The release notes give the SHA-256 of each zip
