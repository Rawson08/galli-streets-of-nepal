# How the game is put together

`src/main.js` starts everything and owns the shared object **G**. Every part gets `G` in its constructor.

G: `THREE scene cam R(renderer) q(quality numbers) tier('low'|'mid'|'high') touch canvas world graph places player camera input ctl crowd traffic life jobs sound ui started time`; `G.on(name,fn)`, `G.emit(name,...)`, `G.spawn()`.

Parts (`traffic crowd life jobs sound ui`) have `async load()` (after the game is already playable), `tick(dt)` (fixed 1/60 s), `frame(dt)` (once per picture). Player and input also tick, camera also frames.

Frame: x = east, y = up, z = south, metres. Heading h: 0 = +z, moving forward = (sin h, cos h). Vehicle MODELS have their nose along +x; a box/instance turned by r has c=cos r, n=sin r, with r = h - PI/2. Nepal drives on the LEFT. The map runs from x -1024 to 1024 and z -1280 to 1024.

| File | What | 
|---|---|
| graph.js | `G.graph.edges/nodes`, `at(edge,s,dir,offLeft)`, `nearest(x,z)`, `route(ax,az,bx,bz)` -> [[x,z]..] with `.metres` |
| specs.js | `SPECS[type]`: every vehicle's size and driving numbers |
| world.js | tiles, `height(x,z,y)` (pass your current y so bridges work), `collide(p,r,y)`, `inside(x,y,z)`, `isPaved`, `parked(x,z,R)`, `movers` (Set of moving boxes `{x,y,z,c,n,hx,hz,skip}`), `taken` (Set of ids of parked things removed), `extra` (vehicles left by the player), `obj[k].near/mid/low` = instanced pieces, `warm(object)` = compile shaders without a stutter, `gl` = GLTF loader |
| facades.js, facade_mat.js | houses: a tile holds one short record per house, the worker (`facades.js`) builds the walls, balconies, windows, shops, roofs and stains from it; `facade_mat.js` is their look (one sheet, `fac.webp`). Tile meshes: `far` (walls, always), `mid` (openings, signs), `near` (small parts, rails, stains). `t.inst` still lists shutters, doors, windows and rails for life.js. `world.after()` brings the bumps (`facn`), stains and, on `high`, the heights (`deep.webp`, tools/bake_heights.py) that give brick, tiles and shutters real depth within 12 m; `world.U.deep.value=0` switches that off. `world.signMap` = the sign picture, also after it is swapped |
| world.js, also | `ground(x,z)` = height that is always known (rough where no tile is loaded); `hide([[x,z],..])` takes away the houses standing on those points; `keep=[{x,z,r,d}]` loads and holds tiles round those points; `update(x,z,force,alt,heading)`; `sunDir` = towards the sun, always up to date. The plain town (town.bin, town.webp) stands wherever no detailed tile is shown and draws the town's long shadows |
| light.js | sun, sky, haze, colours, time of day. `G.setTime('morning','golden','dusk' or 0..24)`, `G.night` 0..1 (lamps on), event `time`; `G.light={dir,color,haze,glow,night,time}`. It changes three's shader pieces, so it must be imported first; every standard material gets haze and both shadows by itself |
| trees.js, trees_kinds.js | every plant: models close by, pictures from 25 directions far away, forest on the hills, shade on the town. `world.trees.clear([[x,z,r]])` keeps a place free, `world.trees.wind` 0..1 (rain raises it) |
| grass.js | grass and wild flowers, drawn wholly by the graphics chip; `GROW` is the one rule for where grass grows, shared with the ground shader in world.js; the way between a house and the road is trodden bare, block paving (`apronAt`) stays free |
| shopfronts.js | open shops: one instanced flat card each, one draw for all. The shader works out the room: goods that stand out of the shelves (a ray walks through a height picture), counter, keeper, tube light. Far: `data/l/shops.webp` (28 kinds). Within 9 m (12 on better chips): one sharp sheet per kind, `data/l/s/N.webp`, laid into a small array of 4 (8) layers. The goods always follow the board above the door: `wares()` in boards.js for made-up boards, the 8th number of realshops_data.json for real ones, `FIT` in tools/landmark_shops.py for the hand-built houses; two equal neighbours show another piece of the picture in other colours. `tools/shop_goods.mjs` goes over the whole map and must report 0 wrong. Goods in front: `SIDE`, `HANG` in life.js. The keeper is a picture with four poses (`keepers.webp`: busy, eyes on you, talking, reaching out), chosen in the vertex shader by time and nearness. Shops of the hand-built houses are listed in `landmark_shops.json` (tools/landmark_shops.py, run it after a change to tools/landmarks). `close()` pulls some shutters down late in the evening (event `shutter` {x,z,up}). Tea, sweets, fruit and momo shops (`SELLS`) and the carts sell a bite: jobs/street.js shows the button, takes the rupees and sends `buy` {what,rs,x,z,o}; town_sound.js `answer()` lets the seller speak (test: tools/buy_test.mjs). `light()` gives lamps.js the pools of light before open shops |
| lamps.js | street lamps on the poles, headlights and tail lights of everything in `G.traffic.list`: glows and pools, no real lights |
| ready.js | while the game loop draws, things whose shader or pictures are not ready are left out for a moment instead of making the picture wait |
| swim.js | On foot in more than 1.2 m of water. Sets on `G.player`: `swim` 0/1, `swimV` m/s, `wade` m, `water` = surface height, `under` m, `rapid` 0..1. Swims through `player.carry(dt,c)` (in place of walking; the inner tube can use it too). moves.js draws it when `G.moves.swims`; `G.river.swim` and `.under` say the same to sound.js; vehicles left in more than 0.9 m turn up on the bank (`washed` event) |
| river.js, river_data.js | `G.river`: `has(x,z)`, `depth(x,z)` (metres of water, below 0 = dry), `level(x,z)` or null, `flow(x,z,out)`, `splash(x,z,size,vx,vz,loud,kind)` (.1 step, 1 bike, 3 fall; emits `splash` {x,z,size,loud,kind: step wheel swim body, depth}), `wading`, `force` (0..1 storm, for tests). Reads `G.weather.rain` 0..1. `near(x,z,load,drop)` (called by World.update) loads the pieces of 512 m within 600-900 m and drops the others; `busy` while one is on its way. The river has its own ground, cut out of the tiles by the worker, which waits for the piece that a tile touches |
| player.js | `mode` 'walk' 'bike' 'scooter' 'drive' 'fall' 'chute'; `type` (null on foot) and `spec`; `pos h v`(m/s ahead) `vy`; `air`, `alt` (metres above ground or roof), `roof`, `slip` (sideways m/s), `accel`. `nearby()` -> `{type,label,target}` or null (one reused object); `enter(target or type name)` -> true/false; `exit()`; `skydive(x,z,up=900)`; `openChute()` -> false when too low; `setMode(m)` = plain switch without parking anything. `box` = where the player is, shaped like a mover, for traffic and people. `vis visH` = smoothed place for drawing. Vehicles push parked things aside (they move to `world.extra`). `heave` (m), `sr` (lean, + = left side up), `sp` (nose down +) = the body on its springs, tuned by `SPECS[type].feel`; each wheel follows the ground in `legs()`. To look at only: collisions ignore them |
| vehicles.js | `player.cars.get(type)`: driving models from data/d (nose +x, nodes `body`, `steer`, `wf0`, `wr1`..., `helm` = steering wheel of Swift, Scorpio, IndianBus), made by tools/bake_drive.mjs; our own seven (Maruti800, WagonR, Swift, Scorpio, IndianBus, CoachA, TVS_Apache) by tools/ownveh instead: `cars.py`/`bus.py` + `make.sh`, or a generated GLB through `bring.mjs`; both end in `pack.mjs`, which writes data/v (near, _m, _l) and data/d. In data/v of these, alpha 0 in COLOR_0 marks the body paint that traffic_draw.js recolours. Look at one: `look.mjs`; drive, crash and light it: `drive_check.mjs` |
| rider.js, chute.js | the player's body and poses; the parachute |
| camera.js | `focus` (where the world loads around), `look(dx,dy)`, `mode` 'chase' or 'free' (drone), `free(on)`, `dropHere()`, `view` 'chase' 'far' 'first' and `nextView()`, `jolt(0..1)` = shake, `heading` = direction for the controls. `follow(dt)` = driver's view or chase.js |
| chase.js | the view from behind: swings round walls (`slide`), comes closer softly, sky dive and parachute views. `off()` = stop hiding things in front of the player |
| nearby.js | walls and parked things near one place: `at(x,z,dt)` then `world` (same questions as world.js, far cheaper), `cast(...)`, `gap(...)` |
| see.js | every lit material turns to a fine mesh between camera and player; materials with `defines.NOSEE` do not (walls, water). Import before anything is compiled |
| sky.js, marks.js | wind streaks and cloud in a sky dive; black tyre lines |
| film.js | `G.film`: the flight behind the title and the opening after Start. `START` (where the player begins), `TITLE` and `OPEN` (camera points) are data at the top; run `tools/film_check.mjs` after moving them or changing the town. `on` = 'title', 'open' or null; `then(fn)` runs fn after the opening; event `filmend`. Tests: add `film=0` to the address to skip it |
| heli.js | the helicopter: one machine (`G.heli`, `rec` = where it stands), helipad (`PAD`), flight (`step`, called by player.js), walls and wires, rotor wind (`life.u.wash`), the way home alone (`auto`), seats for passengers, dials. `player.aloft` is true while it is well above the ground: traffic, people and street jobs ignore the player then. Model: tools/bake_heli.py, then bake_heli.mjs. Checks: `node tools/heli_test.mjs [folder]`, `heli_cost.mjs`, `heli_shots.mjs` |
| jobs/heli.js | Rescue from the river, Sightseeing |
| drone.js | the drone and the ring race (`RINGS`). `camera.launch()`; `camera.craft` is set while it flies and `camera.mode` stays 'free'. Event `drone` |
| cinema.js, film_mp4.js | built into `public/cinema.js`, fetched only from the menu on computers. `SHOTS` are data; each picture is many exposures added up; saves MP4 (H.264, no sound). While it runs `camera.cine` is set |
| input.js | fills `G.ctl`: `x`(-1..1 right+) `y`(forward+) `gas brake`(0..1) `body`(-1..1 the rider's weight on two wheels: 1 pulls the front wheel up, -1 stands up and leans forward; in vehicles the touch stick gives only x and body, never gas or brake) `hand jump run up(-1..1) cam(heading) dragging` |
| moves/ | everything on foot beyond plain walking, fetched after the start as public/moves.js, then `G.moves`. index (which move draws the player), puppet (a pose of 60 numbers, worked out on the bones), loco (walk, run, idle, air; the feet are worked out, back and arms come from recorded clips), clips (recorded moves from data/moves.bin, made by tools/moves_bake.mjs from the clips named in tools/moves_clips.mjs; without the file the moves written by hand are used), swim, falls, holds (edges, pipes, stairheads read from the streets; roof rims, balconies, drainpipes and roof sheds from `t.holds`, ten numbers each, written by facades.js `grip`), climb (one state at a time; `busy` = it moves the player), ride (bus roofs, on and off, gestures, kneeling at the wheel while damage.js repairs), more (bonnet, slide, stumble, sitting, bus door, ledges in a long fall, parcel, long press). Events: `step` `stroke` `grab` `drop` `climbed` `gesture` `shake` `slide`; `slide!` asks for a slide |
| jobs/roofs.js | Roof run and Top of the tole; the way is found in the real houses at the start |
| jobs/tube.js | Tinau tube ride: follows the deepest line of the river, garlands, stones, Get out anywhere. `player.eye` = place of the eyes while he sits in it. Checks: `node tools/river_tube.mjs [picture folder]`; `node tools/river_way.mjs` (diving, climbing out, storm, sounds); `node tools/river_spike.mjs` (long frames along the river) |
| traffic.js | `list` of `{x,y,z,h,v,type,spec,riders}`; `take(v)` removes one so the player can drive it |
| people.js | `list` of walkers; draws riders on two-wheelers too; `spawnAt(x,z)` |
| jobs.js | jobs and money; `markers`, `route` for the map |
| ui.js, map.js | buttons, messages (`say(text,sec)`), `objective({title,sub,time}|null)`, `action(id,label,fn|null)` = context buttons, full-screen map |
| sound.js | all sound; other parts only emit events. Hands and doors (`acts_sound.js`): `G.emit(name,{x,z,...})` with `gate {open,style,w,time,wood}`, `shutter {up}`, `cylinder {force}`, `jar`, `door {kind,open}`, `rope`, `tin`; `tip` 1 or 0 for the bed of a tipper (follows `player.veh.bed`). Loudness table: `node tools/balance.mjs` |

Events: `begin loaded mode(m) enter(type) exit land({x,z,speed,roof,chute}) bump(speed) view(name) camera('free' or 'chase') horn key(code) money(total,delta) jobstart jobend(ok) say`.

Rules: phones first (iPhone Safari and cheap Androids). Instancing for anything that repeats. No allocation in hot loops. Download weight counts: the game must be ready in about 10 s on 9 Mbps, everything else comes later in `load()`. Every model or sound from elsewhere: CC0, CC BY or MIT only, and it goes in `public/CREDITS.html`.

## Drawing only what can be seen (cells.js)

Large meshes keep one draw each, but only the parts in view reach the graphics chip. `sortCells(pos,stride,index,size,ground,wall)` sorts the triangles into squares and by the way they face and returns `mesh.cells`, 13 numbers a row. `install(R)` in main.js picks the rows for every picture and for the sun's shadow picture, and draws them in one call.

- `mesh.off`: one byte a row, 1 = leave out. `mesh.reach`: metres from the eye. `mesh.only='shadow'`: seen by the sun alone. `mesh.least`: no shadow when fewer indices are left.
- The mesh may be moved and scaled evenly, not turned.
- The plain town is one mesh (`world.town`), with `rows` telling which cells belong to which tile.
- Street things (life.js) are kept in whole-number steps; crash.js writes knocked-over things into the same meshes in the order of `mesh.items`.
- Phones: at most 1.1M triangles and 180 draws a picture, shadows included. `PORT=.. node tools/phone_cost.mjs` measures it, `tools/phone_parts.mjs` lists what it is made of.

## The big map

- The map is x -1280..1024, z -1280..1024: 18 x 18 tiles of 128 m (columns -10 to 7, rows -10 to 7). The two western columns (-10, -9) hold the highway at the foot of the hills; tile names and format are as before.
- Houses are numbered by age (`age` in export_world.py: first square, second map, west), so a house keeps its number and its looks when the map grows. Add a new step to `age` for each extension.
- Slopes steeper than about 1 in 5, away from roads and houses, are woods: `forest` in trees_place.mjs, `hill` in the ground shader (leaf ground), no shrines (`world.slope`). `world.bounds` = {x0,x1,z0,z1}; ask `world.within(x,z,margin)`, `world.inset(x,z)` (metres to the nearest edge) and `world.clampIn(p,margin)`. Never use `w.half` as if the map were square.
- Tiles are asked for by distance to the player and to where he will be in about two seconds. `world.cap` limits how many are held (weak phone 24, fast phone 30, middle 72, high 110); the ground under the player always comes. Film and tests with a far view beyond 2 km have no limit.
- The plain town (data/t/r*.bin, squares of 256 m) is read only round the player; the worker makes one mesh of it, so it costs one draw and one shadow draw. `townNear` picks the squares, `rows` tells which cells belong to which tile.
- The river comes in pieces of 512 m of z (`{bed:i}` to the worker). `relevel()` lowers the ground to its bed; decks of bridges stay (`tools/river_pits.mjs`).
- At the edge `player.border()` brakes along the road and turns the vehicle round; long vehicles, or a second try, go through a short dark curtain and stand in the other lane, facing back. `world.rim()` draws a bank where the hills outside stand higher or lower than the streets.
- Making the map: `python tools/export_world.py <repo> <build> <out> x0,x1,z0,z1` in tiles, today `-10,8,-10,8` (about 3 to 6 minutes); copy <out> over public/data. Then, with the server running: `tools/bake_town.mjs`, `tools/trees_place.mjs`, `tools/area_grid.mjs <part> <parts>` and `tools/area_report.mjs free` (free.bin), `tools/jobs_pinch.mjs <part> <parts>` and `join <parts>` (jobs.json). To go further south, give a larger z1 and run the river tools for the new pieces.
- Tests over the whole map come in parts of about a minute: `robot.mjs` (every road), `cars.mjs`, `bridges.mjs`, `borders.mjs`, `river_pits.mjs`, `places_look.mjs` (pictures from the street), `phone_cost.mjs "x,z x,z"`. Tests load only what is near, through `tools/near.mjs`.

## Ground, river and town pictures

After a change to the ground shader or the tiles run `node tools/bake_town.mjs <python>` (town.webp). The river (data/river/{i}.bin, 512 m of z each, i = floor(z/512)): `tools/river_heights.py` reads an exported map, `tools/make_river_long.py` shapes the bed, lets the water run and writes the pieces; the middle comes from `tools/make_river.py` (see the notes at the top of each). After moving houses, roads or stalls run `node tools/trees_place.mjs` (w/places.bin, where every plant stands). Plant models, leaves and far pictures: `tools/bake_trees.mjs`, `trees_hull.py`, `trees_pack.py`.
Vehicles far away (`data/v/*_m.glb`, `*_l.glb`) are one mesh with one picture each: `tools/fuse.mjs`.

Phones: `?phone=strong` or `?phone=weak` forces a level, `?time=dusk` a time, `?check` shows shader errors.
Tests: `shadow_test` (time of day, no freeze), `start_time` (what happens before Start), `hitches` (what makes a picture wait after Start), `cost` (draws and triangles by kind), `look` (pictures from anywhere).

## Memory on phones

A phone closes a page that uses too much memory, so `src/slim.js` gives back what the graphics card already has: `lend(texture)` for pictures, `lendGeo(geometry)` for meshes that nobody reads later. Do not use them for a picture or mesh that is read back (vehicle pictures, near detail and signs). A lost context loads the page again, so nothing needs a second copy.

`tools/memory.mjs` watches the memory of the whole page process while jumping or riding. `DUMP=1` says what it is made of. Never run it, or any browser test, under a `timeout` that can end it early: killing Chrome looks exactly like "Target crashed".

Open yards with few trees are listed in `tools/yards.json`; the exporter and `tools/trees_place.mjs` both read it.

## Lanes built house by house

`public/data/n` holds a second pack in the same format as the landmarks (places `n1` to `n6`, one shared picture sheet). `src/landmarks.js` loads it when it is there; without it the ordinary map houses of that area are missing but the game runs. `src/lanes_data.json` goes with it: which map houses step aside, solid walls, ground kept free of trees and grass, lanes, parked vehicles with their paint, and open drains.

- **Drains** (`src/drains.js`, `G.drains`): `add([{p:[x,y,z,...], w, d, c:[[from,to],...]}])`, `c` being the stretches covered by slabs, in metres along the line. All drains are one draw. `world.dip(x,z)` is how far the ground sinks there, `world.level` is the ground without it.
- **Stream beds** use the same code: a depth over 0.6 m gives a pebble floor with a trickle instead of a cement channel; `lip:0` leaves the cement edge out.
- **Gates** (`src/gates.js`, `G.gates`): `add([[x,y,z of the hinge, turn, width, height, style, colour, stays shut]])`. The leaves near the player are one draw and stand in `world.movers` as solid boxes; the button "Open the gate" comes up within two metres.
- **Paint of parked vehicles**: a sixth value in the `park` list; other parked buses get one of six paints by position.
- **`broad`** boxes: no palms there, broad-leaved trees instead.
- **Boards** (`src/boards.js`): shop boards, billboards, painted adverts and posters are put together in the shader from a name, a trade or product, a style and a palette; nothing is a finished picture. All words, trades, brands, products and colours are in `docs/boards.json`; after a change run `node tools/bake_boards.mjs` (writes `words.webp`, `signs.webp`, `boards.bin`, `src/boards_data.js`). Each tile owns its share of the names (`new Boards(tx,tz,part)`), which keeps equal boards more than 300 m apart, so take every new board from it and only in the tile that owns the place. Boards of real shops stay in `shopsigns.webp`; `TWICE` in `src/facades.js` lists the numbers there that only say what a shop sells, look them up again when that picture is baked anew.

## The department store one can walk into

At Sukkhanagar the player walks through the front doors into five floors: groceries, home and beauty, clothes and shoes, electronics with toys and a food court, and a cinema with two halls. The car park below is joined by the lift and the stairs.

**What is known and what is ours.** Known from public pages: a department store with goods on about four floors and a cinema with two screens in the same building. Known only from local memory: the escalators and the lift are on the left (south) side as one faces the building. Everything else inside (the plan, the shelves, signs, goods, brand names, prices, films on the posters) is made up for this game. No picture of the real inside was used. The names on the packets (list `PK` in `tools/mall/sheet.mjs`) were looked up on the web so that none is a brand we could find for such goods in Nepal or India; look up a new one before adding it.

- `src/mall_plan.js` is always loaded and small: heights of the floors, stairs, escalators, the lift shaft, `mall.height(x,z,y,top)` (the one question "how high does one stand here", also for moving steps, the cabin and the rows of the cinema), `mall.belt` (what carries one along), `mall.eye` (keeps the camera under ceilings), `mall.walls` (thin walls in place of the solid block of the map while it is open). `Mall` fetches the inside at 42 m from the doors and frees it at 75 m.
- `public/mall.js` is its own bundle, from `src/mall.js` (building, lift, doors, what is drawn), `mall_build.js` (shapes and the one material: picture times light worked out beforehand, no real lamps), `mall_goods.js` (what stands on the floors), `mall_cine.js` (top floor), `mall_folk.js` (people, hall sound). It uses the game's copy of three.js, never its own.
- One picture sheet: `node tools/mall/sheet.mjs` paints `public/data/mall/sheet.webp`, the half-size one for phones and `src/mall_sheet.json`.
- The film is `public/data/title/t1_wide.mp4` to `t4_wide.mp4`, the clips of the title. Without them the screen stays a soft blue.
- While he is deep inside, the town is not drawn (`hide`, `show` round the draw call in `main.js`).
- Tests: `tools/mall_walk.mjs` (no browser, walks hundreds of random ways with the game's own walking code) and `tools/mall_test.mjs` (browser).
