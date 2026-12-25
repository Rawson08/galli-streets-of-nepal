# Galli in the browser

The browser version of *Galli: Streets of Nepal*: about 2 x 2.3 km of Butwal at true size, on a laptop or a phone. No engine, no account, no install beyond Node.js.

## Play

```
node tools/serve.mjs
```

Open http://127.0.0.1:8420/. The built game is in `public/`, so nothing has to be installed or built first. On Windows you can double-click `Play in browser.cmd`.

On a phone in the same Wi-Fi: `node tools/serve.mjs 8421 0.0.0.0` (or `Play on phone (same Wi-Fi).cmd`), then type the address it prints into the phone's browser.

`public/` is a plain static site with relative addresses only. It can be put on any web host, also in a subfolder such as `/galli-streets-of-nepal/`.

## Change the code

```
npm ci
node build.mjs
```

`build.mjs` bundles `src/` into `public/*.js` with esbuild. Edit `src/`, never the built files. `.npmrc` sets `legacy-peer-deps`, because the postprocessing package asks for a slightly older three.js; it works with ours.

| Folder | What is in it |
|---|---|
| `src/` | the game. Start with [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| `public/` | the finished site: page, built code, `data/` (map tiles, models, pictures, sounds) |
| `tools/` | tests, and the scripts that make the data |
| `docs/` | how it is put together, where every part comes from (`credits_*.md`), notes on real streets (`streetview_butwal.json`) |

Good to know: the city is cut into tiles of 128 m. A background worker unpacks them and three.js (WebGL 2) draws them. Quality adjusts itself; `?q=low`, `?q=mid` or `?q=high` forces a level, `?touch` shows the touch buttons on a computer.

## Test

Start the server, then in a second window:

```
node tools/play.mjs        # keys, touch, a slow phone
node tools/bridges.mjs     # over and under every bridge
node tools/crash.mjs       # crashes and getting up
node tools/jobs_test.mjs   # jobs
```

The tests drive an installed Google Chrome through Playwright. They are written on Windows (`--use-angle=d3d11`); on Mac or Linux change that option in the script. Another port: set `PORT=8433`. Most other scripts in `tools/` are for one job each; the first line says what for.

`play.mjs` also checks that a slow phone is ready within 10 seconds. That check fails at the moment (about 12 to 14 seconds on a busy PC).

## Make the city data again

Only needed to change the map itself. It takes the big data pack of the Unreal project, which is not published yet, so for now these scripts are here to read and learn from.

1. `python tools/export_world.py <repo> build build/data_next 4`, then copy `build/data_next` over `public/data` (numpy, pillow, scipy)
2. `python tools/surfaces.py`, `python tools/bake_facades.py public/data`, `python tools/export_assets.py`
3. `tools/vehicles_hq.sh`, `tools/bake_far.py`, `tools/bake_hq.py`, `tools/bake_people.py` (Python with `bpy`)

Folders outside the project are set by variables: `GALLI_REPO` (the repository, default `..`), `GALLI_SRC` (downloaded source models and sounds), `GALLI_AUDIO`, `GALLI_WORK`, `PYTHON` and `BPY_PYTHON`. Where to download the sources: the `docs/credits_*.md` files.

## Help

- Know Butwal? Tell us about a wrong street, shop or height in an [issue](../../../issues/new/choose).
- Phones matter most. Tell us your phone, browser and how it ran.
- New models, pictures and sounds: CC0, CC BY, MIT or your own work, added to `docs/credits_*.md`. Nothing taken from other games.
- Player text: plain words, and the dish is "momo", also for many.

## Licences

Code: MIT ([LICENSE](../LICENSE)). The data is not: map ODbL, terrain CC BY-NC-SA 4.0, models and sounds under their own licences. The game with its data is free and may not be sold. Full list: [public/CREDITS.html](public/CREDITS.html).
