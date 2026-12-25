# Real field recordings: credits

These are the game's real ambience beds and one-shots under `assets/audio/real/` (OGG Vorbis, 44.1 kHz). Every
source is from **freesound.org**. I checked each licence on the sound's own page on 2026-10-09. 40 of the 41
sources are **CC0 1.0** (public domain, no attribution needed, though we credit them anyway). One is **CC BY 4.0**
(LukeIRL), and attribution is **required** for it, so it must also appear in the game's credits screen and in the
top-level CREDITS.md. No NC or ND material is used.

Most of the street, temple, rain and night beds were **recorded in Nepal**: Lalitpur, Kalanki, Patan Durbar
Square, Basantapur, Pashupati, Nagarkot, Kaski, and a Kathmandu suburb at night.

How they were processed: the freesound HQ previews (128 kbps MP3) were downloaded into
`<workspace>/downloads/assets/audio_fs<ID>`, with `SOURCE.json` holding the page URL, licence and description. The
script `audio_proc.py` (v6-assets) then did the following:
- It picked the steadiest window of each recording.
- Beds were made seamless with an equal-power tail-to-head crossfade, mixed from one or two recordings,
  loudness-matched to the synthesized bed they replace (-16 to -24 LUFS), and soft-limited to -1 dBFS. They stay
  stereo.
- One-shots were cut at their onsets, given fades, converted to mono, loudness-normalised and limited.

Levels and loop seams are recorded in `levels.json`, and `manifest.json` maps each game sound to its source IDs.

## Attribution required (CC BY 4.0)
- "14_durbarsquare_kathmandu.WAV" by **LukeIRL**, https://freesound.org/s/176025/, licensed under CC BY 4.0
  (https://creativecommons.org/licenses/by/4.0/). Mixed at -4 dB under the Patan walla in `amb/bazaar.ogg`.

## All sources
| ID | Title | Author (freesound user) | Licence | URL | Used in (amb/ or sfx/) |
|---|---|---|---|---|---|
| 731248 | AMB-Walla,Footsteps-PatanDurbarSquare,Nepal-03Aug2023,17.33.19 | soundandmelodies | CC0 1.0 | https://freesound.org/s/731248/ | bazaar |
| 176025 | 14_durbarsquare_kathmandu.WAV | LukeIRL | CC BY 4.0 | https://freesound.org/s/176025/ | bazaar |
| 199901 | bell_rings.mp3 (Pashupatinath) | pashupati_007 | CC0 1.0 | https://freesound.org/s/199901/ | bells, bell_small |
| 246171 | Construction Soundscape | sbda | CC0 1.0 | https://freesound.org/s/246171/ | construction |
| 501820 | traffic jam.wav (Nepal) | isohoo | CC0 1.0 | https://freesound.org/s/501820/ | jam |
| 731232 | AMB-Insects,Birds,PeopleLowMurmur-3Aug2021,0520H-Nagarkot,Nepal | soundandmelodies | CC0 1.0 | https://freesound.org/s/731232/ | morning |
| 731212 | AMB-Night,Insects,Roosters,Birds,Dogs-0319H,16Aug2021-Suburb,Kathmandu | soundandmelodies | CC0 1.0 | https://freesound.org/s/731212/ | night |
| 499711 | night_bird_grasshopper.wav (Nepal) | isohoo | CC0 1.0 | https://freesound.org/s/499711/ | night |
| 325901 | Pigeon Temple.wav (Kathmandu) | \_\_O | CC0 1.0 | https://freesound.org/s/325901/ | pigeons |
| 815675 | AMB-Rainfall at a corn field, Kathmandu, Nepal - 26Jun2025 | soundandmelodies | CC0 1.0 | https://freesound.org/s/815675/ | rain |
| 456909 | Rain in Kathmandu | wielkimi | CC0 1.0 | https://freesound.org/s/456909/ | rain |
| 40700 | rainoncarroof.wav | Spandau | CC0 1.0 | https://freesound.org/s/40700/ | rain_car |
| 344460 | Hard Rain on Car Roof.wav | eRobb4 | CC0 1.0 | https://freesound.org/s/344460/ | rain_car |
| 342965 | Rain on tin roof Nepal | Automatchski | CC0 1.0 | https://freesound.org/s/342965/ | rain_tin |
| 394097 | River with small rapids | Bini_trns | CC0 1.0 | https://freesound.org/s/394097/ | river |
| 698985 | River from mountains (Annapurna trek) | travel_ant | CC0 1.0 | https://freesound.org/s/698985/ | river |
| 502672 | buddhism_ceremony.wav (Nepal) | isohoo | CC0 1.0 | https://freesound.org/s/502672/ | temple_chant |
| 240151 | Tao-Chi-Prayer-Wheels_01-30 | the_very_Real_Horst | CC0 1.0 | https://freesound.org/s/240151/ | temple_chant |
| 731244 | AMB-Street,Car,Bike,Horn,People,MetalWorkshop-Lalitpur,Nepal-14Jul2023 | soundandmelodies | CC0 1.0 | https://freesound.org/s/731244/ | traffic |
| 731218 | AMB-Walla,Motorbikes,Jeep,Music-Sunargaun,Kalanki,Kathmandu-14Jul2022 | soundandmelodies | CC0 1.0 | https://freesound.org/s/731218/ | traffic |
| 731234 | AMB-Village,Rooster,DistantPeople,Insects,Birds,Wind-Kaski,Nepal | soundandmelodies | CC0 1.0 | https://freesound.org/s/731234/ | village |
| 131348 | Bell at Daitokuji temple, kyoto.wav | nahmandub | CC0 1.0 | https://freesound.org/s/131348/ | bell_big |
| 484486 | Motorbike Passing By | JPBILLINGSLEYJR | CC0 1.0 | https://freesound.org/s/484486/ | bike_pass_1 |
| 450702 | scooters pass by slow and medium speed.flac | kyles | CC0 1.0 | https://freesound.org/s/450702/ | bike_pass_2, bike_pass_3 |
| 325915 | Buffalo.wav (Gauriganj, Nepal) | \_\_O | CC0 1.0 | https://freesound.org/s/325915/ | buffalo_1 |
| 177253 | Cow moos | JosephSardin | CC0 1.0 | https://freesound.org/s/177253/ | cow_moo_1..3 |
| 56234 | Crows_02.wav | Q.K. | CC0 1.0 | https://freesound.org/s/56234/ | crow_1 |
| 56233 | Crows_01.wav | Q.K. | CC0 1.0 | https://freesound.org/s/56233/ | crow_2 |
| 75162 | crow.wav | nigelcoop | CC0 1.0 | https://freesound.org/s/75162/ | crow_3 |
| 328730 | Barking_Dog_2.wav | ivolipa | CC0 1.0 | https://freesound.org/s/328730/ | dog_bark_1..3 |
| 328729 | Dog_Bark.wav | ivolipa | CC0 1.0 | https://freesound.org/s/328729/ | dog_bark_4 |
| 264031 | low mid afar explosion 1.wav | Logicogonist | CC0 1.0 | https://freesound.org/s/264031/ | firecracker_1 |
| 140350 | New Years Eve in Peru: fireworks, fire-crackers and rockets | felix.blume | CC0 1.0 | https://freesound.org/s/140350/ | firecracker_2, firecracker_3 |
| 140716 | Firecracker | j1987 | CC0 1.0 | https://freesound.org/s/140716/ | firecracker_4 |
| 273911 | goat.aif | beskhu | CC0 1.0 | https://freesound.org/s/273911/ | goat_1 |
| 182474 | car horn.wav | keweldog | CC0 1.0 | https://freesound.org/s/182474/ | horn_car |
| 423990 | Car horn beep beep two beeps honk honk | AmishRob | CC0 1.0 | https://freesound.org/s/423990/ | horn_car2 |
| 43382 | Rooster chicken calls_2.wav | AGFX | CC0 1.0 | https://freesound.org/s/43382/ | rooster |
| 576041 | Huge Thunderclap | Fission9 | CC0 1.0 | https://freesound.org/s/576041/ | thunder_1 |
| 399656 | sfx_thunder blast.wav | bajko | CC0 1.0 | https://freesound.org/s/399656/ | thunder_2 |
| 237729 | Rain and Thunder 4 | FlatHill | CC0 1.0 | https://freesound.org/s/237729/ | thunder_3 |

## Searched but not used
- **Searched:** freesound queries for kathmandu, nepal, thamel, boudha, swayambhu, bhaktapur, patan, pokhara,
  pashupati, temple bell, singing bowl, om mani padme hum, bhajan, aarti, hawker/vendor, india/delhi traffic and
  horns, rickshaw, dogs, rain on tin/metal roof, monsoon/thunder, birds, cicadas, crickets, river rapids,
  firecrackers/diwali, motorbike/scooter pass-bys, cow, goat, rooster, crow and construction. Wikimedia Commons
  audio for Nepal, Kathmandu and aarti was also searched.
- **Downloaded and verified, but kept for later:**
  - Delhi/Mumbai street atmospheres (CC0): 336468, 263636, 453005. Not used because the Nepal recordings won.
  - Basantapur and Shop-keeper recordings by \_\_O: 325899, 325839.
  - "monks_mantra" by isohoo: 499682.
  - Dapha singing at Machhendranath Temple, Lalitpur, by soundandmelodies (CC0, 731243). A good fit for a future
    evening bhajan layer.
  - Ghanta with leather mallet (274316).
  - "Hotel Nepal lobby" (456918). A possible indoor-lobby bed.
  - Kathmandu Palace pigeons (387564).
  - Hawk-cuckoo "kafal pakyo" from Dharan (699449). A good spring one-shot.
  - Sleeper bus melodic horn (508540).
  - "bus_india" (22721, CC BY).
  - "rain light on tin roof" (451152).
- **Rejected:** anything NC/ND. Examples are several kevp888 India recordings, which are CC BY and usable, but the
  Nepal CC0 sets were better.
- **Kept synthesized:** `amb/wind` (driven by speed), `amb/indoor` room tone, the vendor calls (no CC0 Nepali
  hawker calls exist), engines, sirens and the radio.
