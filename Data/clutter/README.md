# Data/clutter/

Output of `Tools/make_clutter.py`, the street clutter pass: overhead wires, shop signboards, tin awnings, goods outside shops, parked two-wheelers and market stalls.

| Path | Tracked? | Contents |
|---|---|---|
| `sign_atlas.json` | yes | Text, colour and atlas cell for the 64 generic shop boards (`Tools/render_shop_signs.py`) |
| `signs/*.png` | yes | Rendered Devanagari and English boards. The names are generic Terai bazaar names, not real brands |
| `bikes.ginst` | yes | Parked two-wheeler instances |
| `*.gmesh`, `sign_atlas.png`, `index.json` | no (data pack) | Clutter mesh tiles, the 4096² atlas and the tile index |
