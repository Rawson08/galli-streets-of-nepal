# Credits and licences

<!-- browser credits: start -->
## Browser version (`web/`)

Galli is free to play and may not be sold. The terrain is under a non-commercial, share-alike licence, so the game with its data stays non-commercial. The code written for Galli is under the MIT licence, and pieces with their own licence keep it.

The same list, for players: [web/public/CREDITS.html](web/public/CREDITS.html). Paths are inside `web/public/`.

### Map and terrain

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [Roads, buildings, water and names](https://www.openstreetmap.org/copyright) | OpenStreetMap contributors | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | cut to central Butwal, turned into 3D tiles, road graph and map pictures; corrected and added to by hand. The looks of most houses are estimated | data/t, roads.json, map.bin, maps\*.webp, town\*.webp, skyline.bin, places.json, free.bin, jobs.json, w/places.bin |
| [Terrain: FABDEM V1-2](https://doi.org/10.5523/bris.s5hqmjcdj8yo2ibzi9b4ew3sn) | Hawker, Uhe, Paulo, Sosa, Savage, Sampson and Neal (2022), University of Bristol | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) | smoothed, roads and river bed cut in. Made from Copernicus DEM GLO-30, © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA | every height in data/t, data/river, far.bin, land.webp, shore.webp, skyline.bin |
| [Terrain in a few steep valleys: ALOS World 3D 30 m (AW3D30)](https://www.eorc.jaxa.jp/ALOS/en/aw3d30/) | © JAXA | [JAXA terms](https://www.eorc.jaxa.jp/ALOS/en/aw3d30/) | blended into the terrain above | the hills round the town |

### Vehicles

All from Sketchfab, licence CC BY 4.0 as given on each page. Vehicle and brand names belong to their owners, who have nothing to do with this game.

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [2011 - 13 Toyota Kijang Innova 2.0 G [TGN40]](https://sketchfab.com/3d-models/2011-13-toyota-kijang-innova-20-g-tgn40-3069bcbb3ee843a0bd2aa148c7a43130) | untitled.vvti (earlier boiledfish.vvti) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/Innova\*.glb, data/d/Innova.glb |
| [Low Poly 2013 Toyota HiAce](https://sketchfab.com/3d-models/low-poly-2013-toyota-hiace-f83b4ed4d8534efb81def77b6c1b642d) | Alvin.Woodly | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/HiAce\*.glb, data/d/HiAce.glb |
| [TATA 2515](https://sketchfab.com/3d-models/tata-2515-be4e08a68a0441f8a41619c3abd73a3a) | danieljorge435 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels; unused parts of its pictures painted out | data/v/Tata2515\*.glb, data/d/Tata2515.glb |
| [Auto Rickshaw](https://sketchfab.com/3d-models/auto-rickshaw-44776bcb34e04c1a8b9c18a70376304e) | rSquare | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/AutoRickshaw\*.glb, data/d/AutoRickshaw.glb |
| [Autorikshaw - Indian Tuk Tuk](https://sketchfab.com/3d-models/autorikshaw-indian-tuk-tuk-5775d012693741008acff9dad410e92d) | bhagathartworks | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/TukTuk\*.glb, data/d/TukTuk.glb |
| [pulsar 135 ls](https://sketchfab.com/3d-models/pulsar-135-ls-36d04d99171e4d59b540c25d8650dbd5) | e-restrepo1114 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/Pulsar135\*.glb, data/d/Pulsar135.glb |
| [Yamaha Motorcycle Fz 16](https://sketchfab.com/3d-models/yamaha-motorcycle-fz-16-c522b1bae9c2425db12d435ecb5e8783) | Javier.Herrera | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/FZ16\*.glb, data/d/FZ16.glb |
| [Yamaha RX100](https://sketchfab.com/3d-models/7615fba3db6e4e1ebd0d11eac80a0050) | Kamesh.Hamare | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/RX100\*.glb, data/d/RX100.glb |
| [Vino](https://sketchfab.com/3d-models/vino-2205f4e69bc64df3aab03c71ab9d7492) | minghauLoh | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels | data/v/Vino\*.glb, data/d/Vino.glb |
| [Old Bicycle](https://sketchfab.com/3d-models/old-bicycle-17ab00cb733443a2b552a2b620a68087) | Tidominer | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, simplified, compressed; far copies merged into one mesh; driving copies split into body and wheels; frame, wheels, crank and pedals separated | data/v/Bicycle\*.glb, data/v/ride_bicycle.glb |
| [Generic passenger car pack](https://sketchfab.com/3d-models/generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5) | Comrade1280 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, right-hand drive, own lamps, plates and looks, simplified, new picture sheets | data/car: Compact, Hatch, Sedan, Wagon, VanHire, PickupD, Suv, Jeep; wheels and seats of others; t\*.webp |
| [1980s hatchback](https://sketchfab.com/3d-models/1980s-hatchback-fbe2f56fd06f40eaa88388a9c76b6a7c) | MaG80 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | resized, right-hand drive, own lamps, plates and looks, simplified | data/car/Hatch80\*.glb |

### People, animals and moves

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [Microsoft Rocketbox: people, clothes, movements, cow, goat, dog, rooster](https://github.com/microsoft/Microsoft-Rocketbox) | Microsoft Corporation | MIT | bodies and heads recombined, recoloured, simplified; clothes repainted; saris, kurtas, topi, helmets and bags added; animals posed; statues made from posed figures | data/c, data/p, data/l/animals.\*, figures in data/h |
| [Universal Animation Library 1 and 2 (Standard)](https://quaternius.com) | Quaternius | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | worked out again for our figure: walk, jog, sprint, landing, roll, slide, falls, getting up, kneeling, sitting, talking | data/moves.bin, some of data/c/clips.bin |
| [100STYLE dataset: ways of walking and standing](https://zenodo.org/records/8127870) | Ian Mason, Sebastian Starke and Taku Komura | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | single cycles cut out, put on our own figures, feet planted, some arms and backs posed again | data/c: moves of people in the street |
| [Mesh2Motion animations](https://github.com/Mesh2Motion/mesh2motion-app) | Scott Petrovic and others | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | put on our own figures | data/c: moves of people in the street |
| [Generic hand, WebXR Input Profiles 1.0.20](https://github.com/immersive-web/webxr-input-profiles) | Amazon and the Immersive Web contributors | MIT | fingers closed round a bar, mirrored, reduced, sleeves added | data/k/arms.glb |
| [Goat (the one that runs away)](https://poly.pizza/m/d7dImmjtF8E) | Poly by Google | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | smaller picture, compressed | data/j/goat.glb |
| [Momo Stall](https://sketchfab.com/3d-models/momo-stall-cf586acbb3034a8d8b862de46635b350) | scalevalue | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | merged, real size, simplified, smaller picture | data/j/momo.glb |

### Ground, walls, plants and sky

Running bond brick and the tiled band in the same sheets were made for Galli.

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [Painted Plaster Wall](https://polyhaven.com/a/painted_plaster_wall) | Amal Kumar | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001) | Dimitrios Savva, Rico Cilliers | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden, Sergej Majboroda | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Asphalt Pit Lane](https://polyhaven.com/a/asphalt_pit_lane) | Dimitrios Savva | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Gravel Road](https://polyhaven.com/a/gravel_road) | Amal Kumar | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Concrete Pavers](https://polyhaven.com/a/concrete_pavers) | Amal Kumar | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Sparse Grass](https://polyhaven.com/a/sparse_grass) | Amal Kumar | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Red Bricks 04](https://polyhaven.com/a/red_bricks_04) | Rob Tuytel | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Corrugated Iron](https://polyhaven.com/a/corrugated_iron) | Jenelle van Heerden, Dimitrios Savva | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Ganges River Pebbles](https://polyhaven.com/a/ganges_river_pebbles) | Amal Kumar | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Dry Ground 01](https://polyhaven.com/a/dry_ground_01) | Rob Tuytel | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Sandy Gravel](https://polyhaven.com/a/sandy_gravel) | Charlotte Baglioni | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Forest Floor](https://polyhaven.com/a/forest_floor) | eye-candy.xyz | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | evened out, packed into sheets | data/surf\*.webp, data/surfn\*.webp, data/deep.webp |
| [Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal, Jarod Guest | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | made smaller, colours changed | data/sky.webp, sky.hdr, sky_s.hdr, sun.json |
| [LeafSet002, 003, 014, 018, 022, 023, 026](https://ambientcg.com/view?id=LeafSet002) | ambientCG (Lennart Demes) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | single leaves cut out, recoloured, set together as sprays | data/w |
| [Foliage001, 002, 003](https://ambientcg.com/view?id=Foliage001) | ambientCG (Lennart Demes) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | the same, for grass and palms | data/w |
| [Bark007](https://ambientcg.com/view?id=Bark007) | ambientCG (Lennart Demes) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | recoloured, made smaller | data/w |
| [Bark012](https://ambientcg.com/view?id=Bark012) | ambientCG (Lennart Demes) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | recoloured, made smaller | data/w |

### Sounds

Recordings from freesound.org and archive.org. Voices of conductors and sellers are synthetic (Indic Parler-TTS by AI4Bharat and Hugging Face, Apache-2.0) and imitate no real person. Engines, water, wind, horn tunes, jingles and both radio songs are made for Galli; some recordings below only helped to tune them.

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [motorcycle kick-starts, idles for warm-up, and rides away](https://freesound.org/s/516621/) | chromakei | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: motorcycle idle | data/snd |
| [Jerry Honda 125 Kickstart & ride off.wav](https://freesound.org/s/574322/) | 3bagbrew | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: motorcycle engine and kick start | data/snd |
| [Indian Auto rickshaw, start leave and approach](https://freesound.org/s/353664/) | Kriaa | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: auto rickshaw idle | data/snd |
| [Thailand tuk tuk motorcycle taxi on board engine driving various stop start from exhaust left side on mic right side off mic.flac](https://freesound.org/s/177754/) | kyles | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: auto rickshaw engine | data/snd |
| [3008gtrevving.wav](https://freesound.org/s/865222/) | Mihacappy | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: car engine | data/snd |
| [Diesel Start-Idle-Revs MZ000004.wav](https://freesound.org/s/443319/) | DAVESTALKER | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: diesel engine and start | data/snd |
| [G14-08-Diesel Truck.wav](https://freesound.org/s/438077/) | craigsmith | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: truck and jeep engine | data/snd |
| [InsideBus.wav](https://freesound.org/s/66792/) | ViaTorci | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: bus engine | data/snd |
| [Electric Scooter](https://freesound.org/s/697379/) | IENBA | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: City Safari motor; the pattern of tones of the e-rickshaws, the electric cars and the electric micro was measured on it | data/snd |
| [Nissan Maxima burnout (04-25-2009).wav](https://freesound.org/s/71740/) | audible-edge | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: tyre skid | data/snd |
| [freewheel.wav](https://freesound.org/s/494328/) | stib | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: bicycle freewheel | data/snd |
| [Bicycle Spokes And Chain](https://freesound.org/s/751077/) | IENBA | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: bicycle chain | data/snd |
| [material flapping quickly in heavy wind like flag EQd.wav](https://freesound.org/s/406380/) | kyles | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: parachute cloth | data/snd |
| [Rotating Bicycle Bell](https://freesound.org/s/188032/) | AntumDeluge | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: bicycle bell | data/snd |
| [Honk Honk High Pitched Car Horn](https://freesound.org/s/721413/) | FartMuffin | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: two-wheeler horn | data/snd |
| [Car_horn_mid.wav](https://freesound.org/s/164626/) | deleted_user_2104797 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: car horn | data/snd |
| [Car Horn](https://freesound.org/s/517673/) | danlucaz | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: second car horn | data/snd |
| [Klakson Telolet (Indonesian Big Bus Custom Horn)](https://freesound.org/s/371450/) | redafs | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: only measured: the overtones of the pressure horns follow it, its tune is not used | data/snd |
| [BusHorn_LAURENPOND.wav](https://freesound.org/s/635681/) | LaurenPonder | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: horn of the school van | data/snd |
| [Hydraulic Truck Brakes](https://freesound.org/s/823069/) | Filmscore | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: air brake | data/snd |
| [Car Door Close 2](https://freesound.org/s/842580/) | AardsReal | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: door | data/snd |
| [car, engine, start and stop, Chevrolet Lacetti 1.4](https://freesound.org/s/362944/) | AlexanderChe | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: car start | data/snd |
| [3Wheeler Starts](https://freesound.org/s/339682/) | azdipu | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: auto rickshaw start | data/snd |
| [Fast Collision](https://freesound.org/s/332056/) | qubodup | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: bump | data/snd |
| [metal_collision.wav](https://freesound.org/s/386798/) | RichieMcMullen | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: bump, metal | data/snd |
| [BODY FALL - V HVY - DIRT](https://freesound.org/s/504626/) | leonelmail | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: landing | data/snd |
| [Falling body hits the floor](https://freesound.org/s/673424/) | courtneyeck | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: landing | data/snd |
| [Parachute Opening.wav](https://freesound.org/s/596522/) | EugeneEverett | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: parachute opening | data/snd |
| [Asphalt sneakers steps](https://freesound.org/s/851919/) | Vladislav_Sazonov | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: steps on the road | data/snd |
| [footsteps sneakers gravel dirt walk gritty bright.flac](https://freesound.org/s/637557/) | kyles | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: steps on dirt | data/snd |
| [coins 05.wav](https://freesound.org/s/336571/) | Anthousai | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: coins | data/snd |
| [Barking_Dog_2.wav](https://freesound.org/s/328730/) | ivolipa | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: dogs | data/snd |
| [Crows_02.wav](https://freesound.org/s/56234/) | Q.K. | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: crow | data/snd |
| [Rooster chicken calls_2.wav](https://freesound.org/s/43382/) | AGFX | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: rooster | data/snd |
| [bell_rings.mp3](https://freesound.org/s/199901/) | pashupati_007 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: Ram Mandir bell (recorded at Pashupatinath) | data/snd |
| [Bell at Daitokuji temple,kyoto.wav](https://freesound.org/s/131348/) | nahmandub | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: small bell | data/snd |
| [tabla_na.wav](https://freesound.org/s/418377/) | Ninad_P | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: drum in jingles and radio | data/snd |
| [DHOLAK-085-01.wav](https://freesound.org/s/479246/) | iyankc | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: drum in jingles and radio | data/snd |
| [Harmonium Samples - All Keys and Drones](https://freesound.org/s/330410/) | donyaquick | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: harmonium in the radio songs | data/snd |
| [AMB-Street,Car,Bike,Horn,People,MetalWorkshop-Lalitpur](https://freesound.org/s/731244/) | soundandmelodies | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: chowk | data/snd |
| [AMB-Walla,Motorbikes,Jeep,Music-Kalanki](https://freesound.org/s/731218/) | soundandmelodies | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: chowk | data/snd |
| [AMB-Walla,Footsteps-PatanDurbarSquare](https://freesound.org/s/731248/) | soundandmelodies | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: bazaar | data/snd |
| [14_durbarsquare_kathmandu.WAV](https://freesound.org/s/176025/) | LukeIRL | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | cut, filtered, mono, levelled; used for: bazaar (mixed under the one above) | data/snd |
| [AMB-Village,Rooster,DistantPeople,Insects,Birds,Wind-Kaski](https://freesound.org/s/731234/) | soundandmelodies | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: quiet lanes | data/snd |
| [River with small rapids](https://freesound.org/s/394097/) | Bini_trns | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: river | data/snd |
| [River from mountains (Annapurna trek)](https://freesound.org/s/698985/) | travel_ant | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: river | data/snd |
| [VEHDoor_Car_door_movement_CS_USC](https://archive.org/details/SSE_Library_VEHICLES) | USC / Sunset Editorial archive (Craig Smith) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: door latch, rattle, heavy door, slats of the shutter | data/snd |
| [Car_Door_Close_01.wav](https://freesound.org/s/488053/) | BenDrain | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: car door | data/snd |
| [Car Crash (with Glass)](https://freesound.org/s/592388/) | magnuswaker | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: breaking glass in a hard crash | data/snd |
| [metal_collision.wav](https://freesound.org/s/386798/) | RichieMcMullen | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: clang of gate, gas cylinder and tin roof | data/snd |
| [handful-of-coins-008](https://freesound.org/s/847351/) | ilyaShevelev | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, filtered, mono, levelled; used for: coins when paid | data/snd |
| [Field recording 59106_67829 (radio aporee)](https://archive.org/details/aporee_59106_67829) | WallyRe | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | cut to a loop, single loud events held back; used for: bazaar crowd | data/snd |
| [Field recording 60187_69127 (radio aporee)](https://archive.org/details/aporee_60187_69127) | Jean-Francois Cavro | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | cut to a loop, evened out; used for: bus station | data/snd |
| [Field recording 62286_71687 (radio aporee)](https://archive.org/details/aporee_62286_71687) | Jean-Francois Cavro | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | single calls, dulled with echo until no word can be understood; used for: street sellers far away | data/snd |
| [Field recording 60178_69118 (radio aporee)](https://archive.org/details/aporee_60178_69118) | Jean-Francois Cavro | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | single calls, dulled with echo until no word can be understood; used for: street sellers far away | data/snd |
| [Field recording 55111_63012 (radio aporee)](https://archive.org/details/aporee_55111_63012) | Sukanta Majumdar | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | loop; used for: rain on tin | data/snd |
| [Field recording 32732_37616 (radio aporee)](https://archive.org/details/aporee_32732_37616) | brodan | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | loop, mixed under the one above; used for: rain on tin | data/snd |
| [Field recording 64030_73837 (radio aporee)](https://archive.org/details/aporee_64030_73837) | prabuddhamukhopadhyay | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | loop; used for: night insects | data/snd |
| [Field recording 55132_63019 (radio aporee)](https://archive.org/details/aporee_55132_63019) | Sukanta Majumdar | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | background removed; used for: single frogs | data/snd |
| [Field recording 55110_62996 (radio aporee)](https://archive.org/details/aporee_55110_62996) | Sukanta Majumdar | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | loop and single calls; used for: morning birds, crows | data/snd |
| [Field recording 51432_58687 (radio aporee)](https://archive.org/details/aporee_51432_58687) | Piotrek Zyla | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | loop; used for: evening prayer bells | data/snd |
| [Field recording 62101_71475 (radio aporee)](https://archive.org/details/aporee_62101_71475) | Jean-Francois Cavro | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | cut, cleaned; used for: rubber bulb horn | data/snd/horn.mp3 |
| [Field recording 51430_58685 (radio aporee)](https://archive.org/details/aporee_51430_58685) | Piotrek Zyla | [Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/) | cut, cleaned; used for: electric rickshaw horn | data/snd/horn.mp3 |
| [Cow moos](https://freesound.org/s/177253/) | JosephSardin | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, levelled; used for: cows | data/snd/voice.mp3 |
| [goat.aif](https://freesound.org/s/273911/) | beskhu | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | cut, levelled; used for: goats | data/snd/voice.mp3 |

### Water

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [Sierra Water by Rehan](https://patch.gg/rehan/sierra-water) | Rehan and Sierra Water contributors | code MIT, art CC BY 4.0 | the way light gathers on the river bed and rings spread from a splash follow its code, rewritten for phones. None of its art is in the game | public/game.js (src/river.js) |

### Lettering

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [Yatra One](https://github.com/google/fonts/tree/main/ofl/yatraone) | Catherine Leigh Schmidt and the Yatra Project Authors | SIL Open Font License 1.1 | cut down to the letters the game uses | data/ui/yatra.woff2 |

### Code inside the game

| What | Author | Licence | Changes | Files |
|---|---|---|---|---|
| [three.js 0.188](https://threejs.org) | three.js authors | MIT | none | public/\*.js |
| [postprocessing 6.39](https://github.com/pmndrs/postprocessing) | Raoul van Rüschen | [Zlib](https://github.com/pmndrs/postprocessing/blob/main/LICENSE.md) | none | public/game.js |
| [N8AO 2.1](https://github.com/N8python/n8ao) | N8python | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | none | public/game.js |
| [fflate 0.8](https://github.com/101arrowz/fflate) | Arjun Barrett | MIT | none | public/\*.js |
| [meshoptimizer decoder](https://github.com/zeux/meshoptimizer) | Arseny Kapoulkine | MIT | none | public/game.js |

### Made for Galli

The outline of Nepal on boards comes from Natural Earth (public domain). Our own models of a WagonR, a Swift, a Maruti 800, a Scorpio, a Butwal bus and an Apache motorbike, the coach, tipper, tractor, trolley, midi bus, second scooter, e-rickshaws and helicopter (data/v and data/d), and in data/car the school bus, electric micro, coach, nose truck, long bus, high van, long jeep, second micro, small pickup and second hatchback. Everything else not listed above was made for Galli, with AI tools: windows, doors, shutters and house fronts (fac*.webp, stain.webp), landmarks (data/h, apart from the figures), shop insides, goods and boards (data/l), dashboards, stickers and number plates (data/k, apart from the hands; the plate numbers are made up), street furniture (street.glb), the plants' shapes, picture-hunt photos (data/j/ph_*), interface, icons and data/ui/cars.webp (drawn from the vehicle models above).

### Real shop names

The names of real shops on Amarpath and round Traffic Chowk were written down by hand from public street fronts seen in Google Street View. No Google picture, logo or brand artwork is in the game. If a shop is yours and you want its name changed or gone, open an issue. Other boards, brands and adverts are made up.
<!-- browser credits: end -->

## Unreal project (in development): third-party content

**Not redistributed:** the Indian Bus, WagonR, Swift, Maruti 800, Scorpio, Apache RTR 180 and Pulsar 150 models named below were uploaded as CC BY 4.0, but we have doubts about where parts of them come from. They are not in this repository or its data pack, and are to be replaced in the Unreal project. The browser game has its own models instead.

> **How to read this file:** every third-party model, texture and sound used by the game, with its author, source URL and licence. Paths like `/Game/...` are Unreal content paths, built by `scripts/setup_content.py`. The **personal-use (NonCommercial)** section lists optional vehicles that are **off by default**, are excluded from the data pack, and are only fetched with `setup_content.py sketchfab --personal`. Map data: © OpenStreetMap contributors (ODbL). Terrain: JAXA AW3D30 and FABDEM V1-2 (CC BY-NC-SA 4.0), see `map_data/CREDITS.md` and `map_data/terrain_fabdem/CREDITS.md`. The project's own code and art are MIT, see `LICENSE` and `Art/README.md`.

| What | Where in project | Source | Licence |
|---|---|---|---|
| Third-person character, animations, input | /Game/Characters, /Game/ThirdPerson, /Game/Input, /Game/LevelPrototyping | Unreal Engine 5.8 templates (TP_ThirdPersonBP + shared packs) | Unreal Engine EULA |
| Offroad / sports cars | /Game/VehicleTemplate, /Game/Vehicles | Unreal Engine 5.8 template (TP_VehicleAdvBP) | Unreal Engine EULA |
| Building pack materials (water, base masters) | /Game/Building | Unreal Engine 5.8 template resources (Building) | Unreal Engine EULA |
| Trees PCG_Tree_01/02 | /PCGBiomeSample/Meshes (engine plugin) | Unreal Engine PCGBiomeSample plugin | Unreal Engine EULA |
| PBR textures: asphalt_02, worn_asphalt, gravel_road, interlocking_concrete_pavers, concrete_floor_worn_001, red_bricks_04, painted_plaster_wall, sparse_grass (+ staged sets) | /Game/Butwal/PBR | Poly Haven (Rob Tuytel, Amal Kumar, Dimitrios Savva, Rico Cilliers), via an earlier prototype of this project | CC0 1.0 |
| Rooftop water tank (30,940 instances) | /Game/Butwal/Props/Tank500 | "Plastic Water Tank 500 Lts" by Maggadog (https://sketchfab.com/mwangiwambui.wambui), https://sketchfab.com/3d-models/plastic-water-tank-500-lts-52c926f621ff4d61a2fb66a9160b3c91 — modified: textures removed, neutral black material (no TECHNO TANK branding); instanced | CC BY 4.0 |
| PBR textures (fetched 2026-10-12, 2k): corrugated_iron (Jenelle van Heerden, Dimitrios Savva), road_damaged_2 (Dimitrios Savva), sandy_gravel (Charlotte Baglioni), ganges_river_pebbles (Amal Kumar), red_laterite_soil_stones (Amal Kumar), forest_floor (eye-candy.xyz) | /Game/Butwal/PBR, sources Data/pbr_src/<id>/info.json | Poly Haven | CC0 1.0 |
| Park trees (SM_HP_Tree) | /Game/HighPoly_Tree_Model | "HighPoly Tree Model" by Next Spring (Fab), Nanite enabled | CC BY 4.0 (Fab: allows usage with AI: Yes) |
| Ambience beds + horn | /Game/Butwal/Audio | Real field recordings from freesound.org via an earlier prototype of this project (see Data/audio/CREDITS_real_audio.md; 40 CC0, 1 CC BY 4.0: "14_durbarsquare_kathmandu.WAV" by LukeIRL, https://freesound.org/s/176025/) | CC0 1.0 / CC BY 4.0 |
| Engine loops | /Game/Butwal/Audio | Synthesised by an earlier prototype of this project (project's own) | own |
| Median plants MedianBush / MedianPlant / MedianFern (road-divider shrubs, instanced) | /Game/Butwal/Street/Median*, source Data/assets_norm/Median*.glb | Quaternius "Stylized Nature MegaKit" [Standard] (Bush_Common, Plant_1_Big, Fern_1), https://quaternius.com/packs/stylizednaturemegakit.html — via an earlier prototype of this project (bush_a, plant_big, fern_a: joined, rescaled, bush leaves recoloured green; see its CREDITS.md) | CC0 1.0 |
| Terrain, roads, buildings, water, vegetation placement | /Game/Butwal | Generated from map_data (OSM © OpenStreetMap contributors, ODbL; ALOS AW3D30 © JAXA) — see butwal_data/CREDITS.md | ODbL / JAXA terms |

### Sketchfab models (fetched 2026-10-12 via API, licence checked per model; info.json in Data/sketchfab/<uid>/)
| What | Where | Source | Licence |
|---|---|---|---|
| Overhead Water tank | /Game/Butwal/Street, /Game/Butwal/Assets | "Overhead Water tank" by Nodeaxis Interactive (https://sketchfab.com/ar.jethin), https://sketchfab.com/3d-models/overhead-water-tank-1745c92e50b441c6bf6588e11cdba538 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Old Bicycle | /Game/Butwal/Street, /Game/Butwal/Assets | "Old Bicycle" by Tidominer (https://sketchfab.com/tidominer), https://sketchfab.com/3d-models/old-bicycle-17ab00cb733443a2b552a2b620a68087 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Mahindra Bolero camper Model | /Game/Butwal/Street, /Game/Butwal/Assets | "Mahindra Bolero camper Model" by dkdatta1983 (https://sketchfab.com/dkdatta1983), https://sketchfab.com/3d-models/mahindra-bolero-camper-model-3140bc0547e1475ea76295b0cb4fc3a8 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| pulsar 135 ls | /Game/Butwal/Street, /Game/Butwal/Assets | "pulsar 135 ls" by e-restrepo1114 (https://sketchfab.com/EmanuelRestrepoVelez), https://sketchfab.com/3d-models/pulsar-135-ls-36d04d99171e4d59b540c25d8650dbd5 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Auto Rickshaw | /Game/Butwal/Street, /Game/Butwal/Assets | "Auto Rickshaw" by rSquare (https://sketchfab.com/rSquare), https://sketchfab.com/3d-models/auto-rickshaw-44776bcb34e04c1a8b9c18a70376304e — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Mango Tree | /Game/Butwal/Street, /Game/Butwal/Assets | "Mango Tree" by stealth86 (https://sketchfab.com/stealth86), https://sketchfab.com/3d-models/mango-tree-4b186052228d43d8b3fbb63213677de8 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| TATA TRUCK | /Game/Butwal/Street, /Game/Butwal/Assets | "TATA TRUCK" by @ShreyanshChaurasia_12 (https://sketchfab.com/shreyanshchaurasia13), https://sketchfab.com/3d-models/tata-truck-52bb6a5e030c4fde8c3e0ee977447f4f — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Indian  Bus | /Game/Butwal/Street, /Game/Butwal/Assets | "Indian  Bus" by Parth (https://sketchfab.com/khatriparth), https://sketchfab.com/3d-models/indian-bus-67b7998f0f3341a8a96655f96adc1a77 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Tractor Low Poly | /Game/Butwal/Street, /Game/Butwal/Assets | "Tractor Low Poly" by bhagathgoud (https://sketchfab.com/bhagathgoud), https://sketchfab.com/3d-models/tractor-low-poly-6a585922ed344639824958d82d15d0f5 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Electric pole | /Game/Butwal/Street, /Game/Butwal/Assets | "Electric pole" by neverfollow81 (https://sketchfab.com/neverfollow81), https://sketchfab.com/3d-models/electric-pole-7771b94124954cf28006b7fc9b4ce018 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Tvs apache rtr 180 | /Game/Butwal/Street, /Game/Butwal/Assets | "Tvs apache rtr 180" by @ShreyanshChaurasia_12 (https://sketchfab.com/shreyanshchaurasia13), https://sketchfab.com/3d-models/tvs-apache-rtr-180-916198718ea84dd5932b324a1dc5fb61 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Vintage Copper Tea Boiler (Indian Style) | /Game/Butwal/Street, /Game/Butwal/Assets | "Vintage Copper Tea Boiler (Indian Style)" by Praveen Kumar (https://sketchfab.com/PKPS2004), https://sketchfab.com/3d-models/vintage-copper-tea-boiler-indian-style-93f52b0eba8a42aea3bba2c67be1bfdf — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Bodhi Tree | /Game/Butwal/Street, /Game/Butwal/Assets | "Bodhi Tree" by Ashim Shakya (https://sketchfab.com/ashimshakya), https://sketchfab.com/3d-models/bodhi-tree-943594369dc84239bc140e6e7d07a005 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Bolero | /Game/Butwal/Street, /Game/Butwal/Assets | "Bolero" by Waseem Kadri (https://sketchfab.com/Waseem_Kadri), https://sketchfab.com/3d-models/bolero-9f1e594c45e24012b50992bbfeeecda0 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Rolling Shutter | /Game/Butwal/Street, /Game/Butwal/Assets | "Rolling Shutter" by Origicube (https://sketchfab.com/Origicube), https://sketchfab.com/3d-models/rolling-shutter-bd01deecf45d4b429e97c0cb23116f06 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Momo Stall | /Game/Butwal/Street, /Game/Butwal/Assets | "Momo Stall" by scalevalue (https://sketchfab.com/scalevalue), https://sketchfab.com/3d-models/momo-stall-cf586acbb3034a8d8b862de46635b350 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Big plastic water tank | /Game/Butwal/Street, /Game/Butwal/Assets | "Big plastic water tank" by Mouad Hsaine (https://sketchfab.com/ittoKubashi7), https://sketchfab.com/3d-models/big-plastic-water-tank-e9ca331f6e394d498ccdf295c561f2ef — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Free Bamboo Set | /Game/Butwal/Street, /Game/Butwal/Assets | "Free Bamboo Set" by JonhGillessen (https://sketchfab.com/JonhGillessen), https://sketchfab.com/3d-models/free-bamboo-set-e9f9fa5397814f81bf85ad06acf5bf30 — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| TVS Jupiter Grande Scooter | /Game/Butwal/Street, /Game/Butwal/Assets | "TVS Jupiter Grande Scooter" by Shyam Barange (https://sketchfab.com/shyam_barange), https://sketchfab.com/3d-models/tvs-jupiter-grande-scooter-ec06d06938f24660bb244712ac82f1ad — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Low Poly 2013 Toyota HiAce | /Game/Butwal/Street, /Game/Butwal/Assets | "Low Poly 2013 Toyota HiAce" by Alvin.Woodly (https://sketchfab.com/Alvin.Woodly), https://sketchfab.com/3d-models/low-poly-2013-toyota-hiace-f83b4ed4d8534efb81def77b6c1b642d — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Hindu Temple Bell | /Game/Butwal/Street, /Game/Butwal/Assets | "Hindu Temple Bell" by Rush At Games (https://sketchfab.com/rushatgames), https://sketchfab.com/3d-models/hindu-temple-bell-fd30810e3fa84866b1b4f767c083ea6d — modified: merged, rescaled to real size, re-origined (Tools/blender_normalize.py) | CC Attribution |
| Compact hatchback (Hatchback_WarmWhite/Silver/LakeBlue/BrickRed/Graphite) | /Game/Butwal/Street | Galli_CompactHatchback_01 v001 r008 (LOD2), original unbadged procedural model made for this project with an OpenAI agent — merged, re-origined (Tools/make_paint_variants.py) | own |
| Paint variants Pulsar135_* / TVS_Apache_* (Red, Blue, White, Maroon) | /Game/Butwal/Street | Recoloured body-paint texels of "pulsar 135 ls" and "Tvs apache rtr 180" above (Tools/make_paint_variants.py) | CC Attribution |

| Yamaha RX100 | /Game/Butwal/Street/RX100, /Game/Butwal/Vehicles/RX100 | Kamesh.Hamare, https://sketchfab.com/3d-models/7615fba3db6e4e1ebd0d11eac80a0050 | CC Attribution |

| 2013 Suzuki WagonR | Data/sketchfab/71112627f42342099ff95b59e7532663 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | BHP3D, https://sketchfab.com/3d-models/2013-suzuki-wagonr-71112627f42342099ff95b59e7532663 | CC Attribution |
| Suzuki Swift | Data/sketchfab/0c95b53e58f348b4b6f13735707c611e (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | r34maxpro, https://sketchfab.com/3d-models/suzuki-swift-0c95b53e58f348b4b6f13735707c611e | CC Attribution |
| Bus Simulator India - Traffic Cars | Data/sketchfab/a0c72a6277bf4301bb3e5db4ccb194b6 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | Villanueva-Jonatan-32621, https://sketchfab.com/3d-models/bus-simulator-india-traffic-cars-a0c72a6277bf4301bb3e5db4ccb194b6 | CC Attribution |
| Mahindra Scorpio | Data/sketchfab/027c4f62a76e402c8540e3e7670b583e (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | r34maxpro, https://sketchfab.com/3d-models/mahindra-scorpio-027c4f62a76e402c8540e3e7670b583e | CC Attribution |
| Maruti 800 | Data/sketchfab/9defdb3fe2d04bb18d4fbe1a940ca8f7 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | zapkolenko07, https://sketchfab.com/3d-models/maruti-800-9defdb3fe2d04bb18d4fbe1a940ca8f7 | CC Attribution |
| Vino | Data/sketchfab/2205f4e69bc64df3aab03c71ab9d7492 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | minghauLoh, https://sketchfab.com/3d-models/vino-2205f4e69bc64df3aab03c71ab9d7492 | CC Attribution |
| Yamaha Motorcycle Fz 16 | Data/sketchfab/c522b1bae9c2425db12d435ecb5e8783 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | Javier.Herrera, https://sketchfab.com/3d-models/yamaha-motorcycle-fz-16-c522b1bae9c2425db12d435ecb5e8783 | CC Attribution |
| Bajaj pulsar 150 | Data/sketchfab/06fac75c72ed4780a19034447c81e72c (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | @ShreyanshChaurasia_12, https://sketchfab.com/3d-models/bajaj-pulsar-150-06fac75c72ed4780a19034447c81e72c | CC Attribution |
| Autorikshaw - Indian Tuk Tuk | Data/sketchfab/5775d012693741008acff9dad410e92d (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | bhagathartworks, https://sketchfab.com/3d-models/autorikshaw-indian-tuk-tuk-5775d012693741008acff9dad410e92d | CC Attribution |
| TATA 2515 | Data/sketchfab/be4e08a68a0441f8a41619c3abd73a3a (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | danieljorge435, https://sketchfab.com/3d-models/tata-2515-be4e08a68a0441f8a41619c3abd73a3a | CC Attribution |
| 2008 Ashok Leyland Viking Bus | Data/sketchfab/4daaa992332f43419f85783a120cea44 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | Kevin studio Ltd, https://sketchfab.com/3d-models/2008-ashok-leyland-viking-bus-4daaa992332f43419f85783a120cea44 | CC Attribution |
| Toyota Land Cruiser 100 series | Data/sketchfab/8c6e399714754b31b2bc5208c926204a (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | mavogen1, https://sketchfab.com/3d-models/toyota-land-cruiser-100-series-8c6e399714754b31b2bc5208c926204a | CC Attribution |
| 2011 - 13 Toyota Kijang Innova 2.0 G [TGN40] | Data/sketchfab/3069bcbb3ee843a0bd2aa148c7a43130 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | boiledfish.vvti, https://sketchfab.com/3d-models/2011-13-toyota-kijang-innova-20-g-tgn40-3069bcbb3ee843a0bd2aa148c7a43130 | CC Attribution |
| NEW KIA SELTOS 2026 | Data/sketchfab/9b883d7199f64214999e82146ae28dd4 (vehicle pack; parked: /Game/Butwal/Street/<Name>, drivable: /Game/Butwal/Vehicles/<Name>, see "Vehicle pack derived files" below) | rmihir560, https://sketchfab.com/3d-models/new-kia-seltos-2026-9b883d7199f64214999e82146ae28dd4 | CC Attribution |

| 2016 Mazda MX-5 Miata | Galaxy Car Showroom (https://sketchfab.com/adrianaflak09) | CC BY 4.0 | https://sketchfab.com/3d-models/2016-mazda-mx-5-miata-922ff6fec90340ed8cf5aabe38dd1ad2 | Data/sketchfab/922ff6fec90340ed8cf5aabe38dd1ad2 (not yet in game) |

## Personal-use-only assets (NonCommercial licences; the game is not sold)
Stored separately in Data/sketchfab_personal. Remove these before any public or commercial release. Share-alike: modified versions may only be shared under the same licence.
| Asset | Author | Licence | Source |
|---|---|---|---|
| Plymouth Hemi Cuda 1971 | vecarz | CC BY-NC-SA 4.0 | https://sketchfab.com/3d-models/plymouth-hemi-cuda-1971-wwwvecarzcom-6ec34e5a16214b37811611b2ebb1601c |
| 2019 Mazda MX-5 | Ddiaz Design | CC BY-NC-SA 4.0 | https://sketchfab.com/3d-models/2019-mazda-mx-5-a6b5e948430241008f3bee23c2f63624 |
| WSK M21W2 Perkoz motorcycle | Museum of Engineering and Technology, Krakow | CC BY-NC-SA 4.0 | https://sketchfab.com/3d-models/wsk-m21w2-perkoz-motorcycle-e380f26730f54cf0b0aedd6033647150 |
| 2020 Hyundai ix25 - 2022 Hyundai Creta | Ddiaz Design | CC Attribution-NonCommercial | https://sketchfab.com/3d-models/2020-hyundai-ix25-2022-hyundai-creta-fa88bbdbe0df406b8eab167b9591d2f2 |
| 3D Scanned Hyundai i10 (2013) [Free] | agent | CC Attribution-NonCommercial | https://sketchfab.com/3d-models/3d-scanned-hyundai-i10-2013-free-0ff4ce7467b540cbadcb3e17ac78db8a |

### Vehicle pack derived files (Tools/make_vehicles.py, 2026-10-13)
All Sketchfab vehicles above and the personal-use ones are **modified**: junk parts removed (riders on the Bus Simulator
India motorbikes, backdrop cube in the FZ16, shadow/collision boxes in the Maruti 800), turned so the front faces +X,
rescaled to the published real-world length (Seltos also squashed to real width/height), re-origined bottom-centre
(Tools/blender_normalize.py), glTF texCoord fixed, and decimated to a parked LOD (<= 25k triangles, two-wheelers 12k,
Perkoz 30k) -> Data/assets_norm/<Name>.glb. The Maruti 800 source ships one template wheel: three copies were added.
"Bus Simulator India - Traffic Cars" (Villanueva-Jonatan-32621, CC Attribution) was split into 32 separate vehicles
(BSI_Hatchback_01-04, BSI_Luxury_01-04, BSI_SUV_01-04, BSI_Bus_01-03, BSI_Truck_01-03, BSI_Rickshaw_01-04,
BSI_Motorbike_01-04, BSI_Emergency_01-03, BSI_EV_01-02).
Drivable kits (Data/vehicles/<Name>/body.glb + wheel_*.glb, Tools/blender_vehicle_rig.py: wheels cut out and pivoted on
their axles; bodies decimated to <= 150k triangles) exist for WagonR, Swift, Scorpio, Maruti800, Vino, FZ16, Pulsar150,
LandCruiser, Innova, Seltos, RX100, MX5_2016, Roadster and the personal-use Cuda, MX5_2019, Perkoz, Creta.
| What | Where | Source | Licence |
|---|---|---|---|
| Roof-down roadster (Roadster) | /Game/Butwal/Street/Roadster (LOD2), /Game/Butwal/Vehicles/Roadster (LOD1 split into body + 4 wheels) | Roadster_SoftTop_2019 v005 Game Exports, original unbadged model made for this project with an OpenAI agent; inspired by a 2019 MX-5 soft top - design not manufacturer licensed | own (project) |
Personal-use derived files (Cuda, MX5_2019, Perkoz, Creta, i10) carry "personal_use": true in Data/assets_norm/index.json,
Data/vehicles_catalog.json and Data/vehicles_drivable.json. Data/vehicles_config.json "include_personal": false keeps them
out of the street placement (make_street.py / make_clutter.py), the UE import (ue_build_world / ue_import_vehicles) and
the drivable list. Share-alike (Cuda, MX5_2019, Perkoz): the modified meshes may only be shared under CC BY-NC-SA 4.0.
