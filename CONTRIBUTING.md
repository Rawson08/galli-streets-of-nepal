# Contributing to Galli: Streets of Nepal

AI-assisted contributions are welcome. [This project was made that way](docs/HOW_IT_WAS_MADE.md). You are responsible for checking and testing what you submit.

Thank you! The browser game in [`web/`](web/README.md) is the easiest place to start: it needs only Node.js. You can help even if you never open Unreal:
- **Players:** try it on your phone and tell us the phone, the browser and what went wrong.
- **JavaScript people:** the browser game in `web/src/`.
- **Know Butwal (or another Nepali town)?** Report wrong streets, missing landmarks, wrong storey counts, or shop types. A Street View link or a photo you took is ideal.
- **Python people:** improve the generators in `Tools/` and `pipeline/`. Most of the city is made there.
- **C++/Unreal people:** player, vehicle, HUD, pedestrian and traffic code in `Source/`.
- **3D artists:** Nepali-specific props (water tanks, shutters, tempos, safa tempo, signboards) under a CC0, CC BY or MIT-compatible licence.
- **Translators and voice:** Nepali and English text and dialogue.

## Ground rules
1. **Real places only, checked against evidence.** A map pin is not proof. Something is "confirmed" only when it is physically visible in Street View or in a photo. Put the evidence (link, date) in the `basis` field of the JSON you edit. Unknown values stay `null` or "estimate"; never make up dimensions.
2. **Era: 2024 or later.** Model what exists from 2024 onward. Projects that were proposed but never built stay out.
3. **Respect privacy.** No faces, number plates or private addresses. Do not add anyone's home. Shop names may come from public signboards only.
4. **Licences.** Only add assets under CC0, CC BY or your own work under MIT/CC BY. Add every third-party asset to [CREDITS.md](CREDITS.md) with author, URL and licence. No NonCommercial, NoDerivatives, "editorial" or ripped game assets in the default build.
5. **Never commit secrets** (API tokens, `llm_config.json`). `.gitignore` already covers them; see [secrets/README.md](secrets/README.md).
6. **Variety by rules, not copy-paste.** Buildings, tanks and facades come from rules and seeded probabilities in `Data/*_rules.json`, not from duplicating one asset by hand.
7. **Scripts never delete.** Old outputs are moved into `.trash/`. Please keep that habit in new tools.
8. Player-facing text: the game is **"Galli: Streets of Nepal"**. Keep other games' names out of the UI. And it's "momo", not "momos".

## Workflow
1. Fork the repo, then create a branch: `git checkout -b fix/devinagar-bridge-height`.
2. Set up: [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md). For Python-only work, `pip install -r requirements.txt` plus the data pack is enough.
3. Make the change. Run the relevant checks:
   ```powershell
   python -I Tools/test_market.py                # seconds, no data pack needed
   python -I Tools/test_character_resolution.py  # seconds: the character gate
   python -I Tools/test_character_zones.py       # ~1.5 min
   python -I Tools/test_clutter.py               # ~3 min; geometry checks are held by the character gate for now
   python -I Tools/test_road_profile.py          # ~6 min: road smoothing, full dataset
   python -I Tools/test_roads_v2.py              # ~5 min: road surfaces; run it alone, it has a speed limit
   ```
   For the browser game run the tests in [web/README.md](web/README.md#test).
   If you changed Unreal geometry, rebuild the level with `python scripts/setup_content.py build`, take a screenshot tour with `powershell -File Tools/tour.ps1`, and attach before/after screenshots to the PR.
4. Open a pull request. Describe **what** changed, **why** (with evidence links for real-world facts), and **how you tested** it.

## Code style
- **Python 3.13**, standard library plus `requirements.txt`. Resolve file paths with `from galli_paths import gp` and never hard-code `C:\` or `D:\`. Scripts must stay runnable with `python -I`.
- **C++:** Unreal conventions (`A`/`U`/`F` prefixes, `UPROPERTY`/`UFUNCTION`), tabs, and one class per file pair. Test entry points are opt-in command-line switches (`-GalliDriveTest=...`) and must not change normal play.
- **JSON rules:** keep a `basis` string next to every non-obvious number, saying where it came from.
- **Coordinates:** local metres east/north from the Traffic Chowk origin; UE uses X = north, Y = east, in centimetres. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#coordinates).
- **Commits:** imperative mood ("Add Devinagar bridge railings"). Keep them small and focused.

## Good first issues
- **Review pending buildings.** 1,424 buildings are held by the [character gate](docs/GETTING_CONTENT.md#the-character-gate); resolving them unlocks full city rebuilds.
- **Build the Unreal level from a fresh clone** and report what breaks. Nobody has done it yet.
- Fill in `basis` evidence for estimated values in `Data/level_overrides.json` and `Data/building_rules.json`.
- Add more generic Devanagari shop names to `Tools/render_shop_signs.py`. They must be generic, with no real brands.
- Add a `--help` usage text to scripts that lack one.
- Port the `Tools/*.sh` build scripts to PowerShell.

## Code of conduct
Be kind and constructive. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
