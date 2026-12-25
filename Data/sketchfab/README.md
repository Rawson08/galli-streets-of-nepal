# Data/sketchfab/

Third-party models from Sketchfab, one folder per model uid. They were downloaded through the official API **only when the model is marked downloadable and licensed CC0 or CC BY**.

- `<uid>/info.json` (tracked): name, author, author URL, model URL, licence, triangle count and fetch time. This is the attribution record. Every model is also credited in [CREDITS.md](../../CREDITS.md).
- `<uid>/model.glb` (git-ignored): comes from the data pack, or run `python scripts/setup_content.py sketchfab` with **your own** token (see [secrets/README.md](../../secrets/README.md)).

`Tools/make_vehicles.py` and `Tools/blender_normalize.py` turn these into the normalised props and vehicles in `Data/assets_norm` and `Data/vehicles`.
