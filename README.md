<p align="center"><a href="https://galli.pasalpay.com"><img src="docs/images/galli-in-motion.webp" alt="Moving pictures from the game: a wheelie along a street in Butwal, a scooter ride past sari shops, a jump from the bridge into the Tinau river." width="100%"></a></p>

<h1 align="center">Galli: Streets of Nepal</h1>

<p align="center"><strong>A real Nepali town you can ride, drive, climb and swim through, in your browser.</strong><br>Free, open source, on a laptop or a phone.</p>

<p align="center"><a href="https://galli.pasalpay.com"><strong>Play it now</strong></a> · <a href="#what-you-can-do">What you can do</a> · <a href="#controls">Controls</a> · <a href="web/README.md">Build it</a> · <a href="CREDITS.md">Credits</a></p>

---

This is Butwal, where the hills of Nepal meet the plains. About 2 x 2.3 km of it, at true size: the bus park, Traffic Chowk, Amarpath, Hospital Line, the Tinau river and its bridges, Jitgadhi fort, and the small lanes, the *galli*, in between.

- **Ride** about fifty vehicles, from a bicycle to a coach, a tractor and a helicopter
- **Float** down the Tinau in an inner tube
- **Climb** houses and run across the roofs
- **Crash**, and watch it again in slow motion
- **Stay out** until the lamps come on

## A look around

<img src="docs/images/purano-buspark.jpg" alt="A row of small shops with awnings beside a wide road, a bus passing, green hills behind" width="100%">
<sub>The shop row at Purano Buspark, seen from above</sub>

<img src="docs/images/galli-air-over-the-tinau.jpg" alt="A white and blue helicopter above a river and a town between forested hills" width="100%">
<sub>Galli Air over the Tinau</sub>

<table>
<tr>
<td width="50%"><img src="docs/images/traffic-chowk.jpg" alt="A busy crossing between hills, with cars, shops and people"><br><sub>Traffic Chowk</sub></td>
<td width="50%"><img src="docs/images/amarpath.jpg" alt="A narrow shopping street with prayer flags, sari shops and people"><br><sub>Amarpath</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/images/bicycle-shop.jpg" alt="A red bicycle shop with tyres on the wall and a man repairing a wheel"><br><sub>Purano Buspark</sub></td>
<td width="50%"><img src="docs/images/tinau-bridge.jpg" alt="A bridge with railings over a river, people washing clothes on the bank"><br><sub>The bridge over the Tinau</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/images/painted-bus.jpg" alt="A white bus with painted eyes and marigold garlands"><br><sub>The bus to Kathmandu</sub></td>
<td width="50%"><img src="docs/images/wheelie.jpg" alt="A motorbike on its rear wheel"><br><sub>One wheel is enough</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/images/evening-over-butwal.jpg" alt="Rooftops with water tanks in evening light, hills behind"><br><sub>Evening over the roofs</sub></td>
<td width="50%"><img src="docs/images/parachute-over-tinau.jpg" alt="A parachute over the river and the town"><br><sub>Down by parachute</sub></td>
</tr>
</table>

<sub>All pictures are from the browser game at its highest quality, with the buttons and map hidden. On a phone it looks simpler.</sub>

## Play it now

**https://galli.pasalpay.com** in any newer browser, on a computer or a phone (turn it sideways). Nothing to install. It is an early test version.

### Or run it on your own computer

You need [Node.js](https://nodejs.org) and this repository ([download the ZIP](../../archive/HEAD.zip) or `git clone`). Then:

```
cd web
node tools/serve.mjs
```

Open **http://127.0.0.1:8420/**. That is all. On Windows you can double-click `web/Play in browser.cmd`.

**On your phone:** connect it to the same Wi-Fi, run `node tools/serve.mjs 8421 0.0.0.0` in `web/`, and type the address it prints into the phone's browser.

A computer from the last ten years or a normal phone is enough. The picture adjusts itself to what your device can do.

## What you can do

- **Drive on the left** in cars, bikes, an auto rickshaw, a City Safari, a microbus, a bus and a truck, with a view from behind or from the driver's seat.
- **Earn money:** deliver parcels and hot momo, carry passengers, catch a runaway goat.
- **Race** by day or night, in cars or on two wheels, or against the clock over the roofs.
- **Go anywhere on foot:** climb, jump, swim, dive, or drop in by parachute or helicopter.
- **Look for** thirty paper kites and for the places on the postcards.
- **Take pictures** with a drone or a free camera, in sun, rain or at night.

## Controls

| Key | Action |
|---|---|
| W A S D | walk, drive |
| Mouse, wheel | look, zoom |
| E | get in or out |
| Space | jump, handbrake |
| Shift | run, pedal hard |
| Enter, then 4 5 6 | do what is offered |
| Q / X | wheelie / stand on the pegs |
| C, G | change view, horn |
| V, M | vehicles, map |
| P | parachute jump |
| B, O, T | drone, free camera, photo |
| R | back to the start |
| Esc | menu |

On a phone: thumb stick, Go and Brake buttons. Tap the round map to open the big one.

## Honestly unfinished

- One town, not all of Nepal. The far hills are only scenery, and you cannot leave the map.
- Roads, rivers and house shapes come from open maps. The look of most houses is a careful guess; about 200 shop signs and a handful of landmarks were checked against real streets.
- You cannot go into most houses.
- No multiplayer, no story.
- It is tested in Chrome on Windows and in phone mode there. Real phones, Safari and Firefox need more testers.

Found something wrong? [Tell us](../../issues/new/choose). If you know Butwal, your eyes are worth more than any map.

## The PC version

A larger version in Unreal Engine 5.8 is **in development**. There is nothing to download yet. Its source is here for people who want to look or help:

| Folder | What it is |
|---|---|
| [`web/`](web/) | **the browser game** |
| [`Source/`](Source/), [`Config/`](Config/) | Unreal game code and settings |
| [`Tools/`](Tools/), [`Data/`](Data/) | Python generators and the rules they follow |
| [`map_data/`](map_data/), [`pipeline/`](pipeline/) | the map package of Butwal, and how it is made |
| [`Art/`](Art/) | models made for the project |
| [`docs/`](docs/) | guides: [getting started](docs/GETTING_STARTED.md), [content](docs/GETTING_CONTENT.md), [architecture](docs/ARCHITECTURE.md) |

## Help out

Report a wrong street, try it on your phone, fix a bug, draw a Nepali prop: [CONTRIBUTING.md](CONTRIBUTING.md). For the browser game start with [web/README.md](web/README.md).

## Made with a lot of help from AI

The code, many of the models and most of the text were made with a lot of help from AI: Claude and OpenAI models. The idea, direction, local knowledge and testing come from a person from Butwal. [More about how it was made](docs/HOW_IT_WAS_MADE.md).

## Licences

- **Code and our own art:** [MIT](LICENSE).
- **The game may not be sold.** Its terrain (FABDEM) is CC BY-NC-SA 4.0: free to use and share, not for commercial use.
- **Map:** © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL.
- **Models, pictures and sounds by others:** each under its own licence, all named in [CREDITS.md](CREDITS.md).

A free fan project. Shop and brand names belong to their owners, who have nothing to do with this game. If a sign with your shop's name should be changed or removed, open an issue.
