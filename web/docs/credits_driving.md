The Maruti800, WagonR, Swift, Scorpio, IndianBus, CoachA, TVS_Apache, Tipper, Tractor, Trolley, Scooter2, MidiBus, ERick, ERick2, ERick3, ELoadOpen, ELoadBox, ELoadCage and ELoadTarp are own work of the Galli project, made with AI help by the scripts in `tools/ownveh` (nothing taken from outside models, photos or textures). The truck's cab figure was taken out; the painted panel there is ours (`tools/ownveh/truck_panel.mjs`). The same goes for `public/data/d/Parts.glb`: wheel covers, dashboard cloth, flowers, fan, frame, flag, hanging khukuris and the brass Buddha and Ganesh of the vehicle workshop, made by `tools/bake_parts.py` and `tools/bake_figures.py`; and for the workshop hall (`src/hall.js`). The name of the hall is made up.

The other driving models in `public/data/d` are made by `tools/bake_drive.mjs` from the street models already in `public/data/v`, so the credits already given for those cover them. Extra changes to mention: wheels and steering split off.

Horns in `public/data/snd/horn.mp3`, cut into short pieces and put into one file:
- rubber bulb horn: https://archive.org/details/aporee_62101_71475 by Jean-Francois CAVRO (radio aporee), Public Domain Mark
- electric rickshaw horn: https://archive.org/details/aporee_51430_58685 by Piotrek Zyla (radio aporee), Public Domain Mark, engine noise taken out

The melodies for going back are played by the program itself: a few notes of "Für Elise" (Beethoven, public domain) and two short tunes of our own.

Makers' names, signs and foreign number plates are taken off the other vehicles (Tata2515, FZ16, RX100, Pulsar135, AutoRickshaw) by `tools/ownveh/unbrand.mjs`; it reads the packed files from before that step (put them in `build/brand_src/v` and `/d`). A vehicle that is baked again must go through it again. Names shown to the player stand in `src/carnames.js` (all invented); the internal keys stay, because saves use them.

## The vehicles in `public/data/car`

- Compact, Hatch, Sedan, Wagon, VanHire, Mpv (the VanHire body in other proportions, stands for the type `Innova`), PickupD, Suv, Jeep, and wheels and seats of others: after **Generic passenger car pack** by Comrade1280, https://sketchfab.com/3d-models/generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5, CC BY 4.0. Changes: resized, right-hand drive, own lamps, number plates and looks, simplified, new picture sheets (`tools/variety`).
- Hatch80: after **1980s hatchback** by MaG80, https://sketchfab.com/3d-models/1980s-hatchback-fbe2f56fd06f40eaa88388a9c76b6a7c, CC BY 4.0. Same changes.
- BusLong, TruckNose, VanHigh, JeepLong, Micro2, PickupS, Hatch2, SchoolBus, EMicro and Coach: bodies made for Galli with AI help. Micro2 also stands for the type `HiAce`.

## The green tuk-tuk

The type `TukTuk` is **Auto Rickshaw** by rSquare, https://sketchfab.com/3d-models/auto-rickshaw-44776bcb34e04c1a8b9c18a70376304e, CC BY 4.0 (the model of the type `AutoRickshaw`). Changes: painted new in green with a yellow hood by `tools/variety/greenauto.mjs`.

The outside models formerly used for the types `Innova`, `HiAce` and `TukTuk` are no longer in the game.
