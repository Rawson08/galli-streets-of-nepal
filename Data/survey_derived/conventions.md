# Butwal road markings, footpaths and signs: what the Street View survey shows

Generated 2026-10-14 from the read-only survey at `<workspace>/dot_work/survey/out`. The survey covers May–Aug 2024 Street View; most of it is May 2024. Only Street View observations are used here, and anything the survey does not state is marked UNKNOWN. Counts are **distinct camera sites**, meaning positions rounded to about 10 m. Many sites come from short chains of neighbouring cameras on the same street, so a high count can mean only one or two streets. Read the counts as a rough guide to how common something is, not as a citywide rate.

- Source records: `markings_observations.json` (151 records, 133 sites), `footpath_observations.json` (244 records, 203 sites) and `sign_observations.json` (13 signs).
- Road groups come from `roads.geojson`. Mahendra and Siddhartha are the named `trunk` roads. Town main roads are `secondary`, `tertiary` and `trunk_link`. Minor lanes are `residential`, `unclassified`, `service` and `track`. When the text describes a highway, arterial, median or marked road, the highest-class road part within the nearest distance + 10 m is used.
- **Caveat:** OSM tags several town-core commercial streets as `residential`. Those streets therefore show up under "minor lanes", and they hold most of the minor-lane marking and kerb-paint hits.
- **No numeric footpath or kerb dimension appears anywhere in the survey.** Every width and height is UNKNOWN or qualitative ("raised", "low", "narrow").

## 1. Mahendra Highway (13 marking sites, 9 footpath sites; confidence medium)
- **Marked:** 11 of 13 sites are marked and 1 is unmarked. The unmarked site is the May 2024 unsealed gravel approach near Milan Chowk (local −20, −1787). The handoff calls it a historical exception, so do not apply it elsewhere.
- **Centre line:** white/pale **dashed**, stated at 2 sites, both on the western rural section (−5312, −1919) and (−4914, −1914). The pattern is not resolved at the other 9 marked sites.
- **Edge lines:** **yellow** at 6 sites.
  - Near the Tinau/Mahendra crossing (−223, −26) the edge line is faded and continuous. Nearby (−219, −20) it shows as "yellow line segments".
  - At the eastern site (1864, −2239) the edge lines are faint.
- **Zebra crossings:** white transverse bars.
  - Mahendra highway crossing near camera 27.7017, 83.4640 (local −223, −26 and −219, −20). The handoff says these two views are probably the same crossing context.
  - Mahendra Chowk southwest view (−72, −392).
- **Arrows, stop lines and lane lines:** none recorded (UNKNOWN).
- **Kerb paint:** black/yellow alternating at 2 sites (Mahendra Chowk monument island, and a kerb run near −91, −539).
- **Footpaths:** 4 statements of "no continuous/uniform footpath" on rural and edge sections. Formal footways appear only near Hospital Line / Mahendra Chowk: a pale slab-like footpath with a raised kerb (−91, −539). Elsewhere there are rough shoulders and forecourts.

## 2. Siddhartha Highway, including the shared Siddhartha/Mahendra section (8 marking sites; confidence low to medium)
- **Marked:** 3 marked, 3 unmarked, 2 unknown.
- **Centre and lane lines:**
  - On the divided carriageway there is a **dashed lane divider** between same-direction lanes. This was seen at the Milan Chowk south approach (−92, −1816), where one dashed divider gives two lanes.
  - Very broad section (−68, −3752): pale dashed lines plus **diagonal hatching**.
  - No two-way centre line is recorded, because the road is median-divided.
- **Edge line:** yellow at 1 site (134, 817).
- **Kerb paint:** **black/yellow alternating** at 6 sites, the most consistent highway convention. It appears on the planted fenced median kerbs, the Traffic Chowk booth island and roadside islands. Black/white **rail posts** appear at 1 site (Milan Chowk west side).
- **Medians (context for markings):** raised planted median with a red base or low red wall and metal mesh fence. Traffic Chowk south has median gaps at TC-C2/C3 (local about 0, −122 to −135).
- **Footpaths:** raised footway on the frontage side.
  - Concrete/slab at 3 sites. One is a raised pale slab walkway with white rails (−3, 1412).
  - Kerb heights are qualitative: "raised" at 5 sites, "low" at 3.
  - Kerb colour is black/yellow at 1 site and black/white at 1.
- **Contradiction:** Milan Chowk has a dashed divider at (−92, −1816), but the shared section 100 m north (−93, −1714) has "no clear painted lane divider". Both are May 2024. The difference is probably wear or the camera view; treat it as low confidence.

## 3. Town main roads (secondary/tertiary; 30 marking sites, 37 footpath sites; confidence medium)
- **Marked:** 14 marked, 8 unmarked, 9 unknown. The unmarked sites are mostly west-bank and outer roads (−1879, −2262), (−2389, −3159), (−3333, −5244), plus the southern black/white-kerb street (100–190, −3770).
- **Centre line:** white/pale.
  - **Dashed** at 3 sites (559, −1237), (295, −1297), (795, −1190).
  - **Double/paired** at 3 sites: (−262, −605), (−269, −500), and "twin centre lines" at (−137, −3648).
- **Lane lines:** dashed or broken pale side-lane marks at 3 sites.
- **Edge lines:** yellow at 2 sites. Yellow "outer lines" are also mentioned on the paired-centre road at (−262, −605).
- **Zebra crossings:**
  - Dharma Path vicinity, near the school-associated side mouth (559, −1237), May 2024. Also listed in the handoff as CROSS-SE.
  - (295, −1297), "transverse white crossing bars ahead", May 2024.
- **Kerb paint:**
  - **Black/white alternating** at 9 sites. Most are one connected southern street around local (100–450, −3740 to −3776), with plain slab footways on both sides.
  - "Striped kerbs" with colours not stated at 4 sites, at bridge decks and west routes, for example (−1185, −1827) and (−1949, −1842).
  - Black/yellow striped **support** at the Devi Path junction island (−735, −1803).
- **Footpaths:**
  - 25 formal-footway statements. Materials: concrete/slab 6, **pavers** 5, paved but material unresolved 3, earth 3, unknown 9.
  - The paver footway with red/yellow bands and repeated outlines is on the eastern street around (1083–1105, −1467 to −1487).
  - Raised kerbs are stated at 8 sites.
  - 5 statements say there is no continuous footpath.

## 4. Minor lanes (residential/unclassified/service; 80 marking sites, 135 footpath sites; confidence medium)
- **Unmarked is the norm:** 45 unmarked against 24 marked, from 13 different neighbourhood chains.
- **Where marked:**
  - Town-core commercial streets have **yellow edge lines or edge segments** at 16 sites. Examples: around Traffic Chowk west and south (−108, −51), (−113, −91), (−152, −13), (−160, 115) and (−26, −575). New Road / Shrawan Path has a pale dashed centre and yellow edge at (56, −470).
  - West-bank Tinau roads have yellow edge plus white centre paint (−617 to −595, 752–926), with the colour stated but not the pattern.
  - Madan Path has a white dashed centre and short yellow edge marks (1338, −1499).
- **Centre line, where stated:** white/pale. Dashed at 5 sites; colour only at 4.
- **Kerb paint:** **black/yellow alternating** at 13 sites, all on core commercial or arterial-like streets (New Road and Shrawan Path −220…−238, 637–769; 56, −470; 13, −155). Black/white at 4 sites.
- **Footpaths:**
  - Mostly **frontage aprons/plinths, not formal footways**: 110 apron items against 17 formal footways, plus 21 "no continuous footpath" statements.
  - Apron materials: concrete/slab 37, paved but unresolved 16, pavers 12, earth/gravel 9, tile 5, brick 3, unknown 40.
  - Common features alongside aprons: open edge channels (naali) crossed by slabs or bar grilles, and individual raised steps.
  - Kerbs are mostly "low" (21) against "raised" (4).
  - Formal footways are tied to core streets: interlocking pavers, tile, or a raised red/pale paver strip with a yellow textured band (56, −470).

## 5. Signs (13 records; all content unread unless noted)
| Type | Count | Where |
|---|---|---|
| Direction board, often arrow-shaped | 5 | One reads **लक्ष्मी पथ** with a left-pointing arrow (107, −3323). Others are Nepali "path" boards (235, −549) and (183, −379), a red-arrow white board (112, −3533), and a blue directional board with a round plaque on the Siddhartha south island (−68, −3752). |
| Sign panel or plate of unknown meaning | 4 | Mahendra crossing island: large framed panel on a banded pale-blue pole, plus a worn round plate on an angled stem (−219, −20). Small rectangular sign on a crossed-bar base (−219, 638). Red-backed rectangular sign on a striped support (3058, −2829), more than 50 m from any modelled road. |
| Roadside frame with round "78" marker | 1 | Mahendra Highway island (−223, −26); function unverified. |
| Sign-like fixture on a black/yellow striped support | 1 | Devi Path junction island (−735, −1803). |
| Median-pole advertising/sign plates | 1 | Siddhartha median north (85, 444). |
| Junction-island booth | 1 | Traffic Chowk (6, 11): small glazed booth with blue/white/red bands. Traffic or police function is **not verified**. |

- **No traffic signal has been positively verified anywhere.** The Traffic Chowk check covered the north and south views only; absence is not proven.
- No stop, give-way or speed signs, gantries, or km stones are recorded.
- `street_objects.csv` contains no signs (one utility pole, one high-mast lamp).
- Do not assign regulatory meaning to unread plates.

## 6. Named places
- **Traffic Chowk (0, 0):**
  - Patched asphalt main carriageway with **no clear painted lane divider** near the camera.
  - **No zebra and no signal head** in the north/south views (July 2024).
  - Curved **black/yellow kerbed** booth island; raised footways at the east and west.
  - The median south of the chowk has gaps at TC-C2/C3.
  - Commercial streets just west and south have yellow edge segments and raised shop aprons.
- **Mahendra Chowk (−81, −390):**
  - **White crossing bars** in the southwest view (July 2024).
  - Black/yellow kerbed, black-fenced monument island.
  - On the Hospital Line approach: planted median with a red wall, pale slab footpath and raised kerb.
- **Milan Chowk (−63, −1809):**
  - Siddhartha south has a dashed lane divider and a black/yellow median kerb (May 2024).
  - The Mahendra approach is unmarked and unsealed (May 2024).
  - The shared section has no clear divider.
  - Black/white rail posts on the west side.
- **Golpark (37, 1121):**
  - The nearest record is 92 m away at (74, 1205): a "public arterial" with white broken lane marks, white edge lines, a white-railed raised island and black/yellow kerb paint.
  - OSM tags this part as residential (1424094297_0), which may be a class mismatch.
- **Bus Park (−163, −851):** no marking, footpath or sign records within 150 m. Everything is UNKNOWN.

## 7. Contradictions and caveats
1. **Edge-line colour:** yellow everywhere it is stated (25 sites), except the Golpark arterial, which has "white … edge lines" (74, 1205).
2. **Kerb-paint scheme:** two different schemes appear.
   - Black/yellow (22 sites, including the striped island supports) is used on medians, islands and core streets.
   - Black/white (15 sites, including rail posts) is concentrated on one southern street (y ≈ −3770), the Siddhartha south twin-centre section (−137, −3648) and Milan Chowk rail posts.
   - Do not apply one scheme citywide.
3. **Siddhartha divider:** present at (−92, −1816) but absent 100 m north (see section 2).
4. **Mahendra Highway surface:** marked asphalt on most sections, but unmarked unsealed in May 2024 near Milan Chowk.
5. **Duplicate zebra views:** the two Mahendra zebra views (−223, −26) and (−219, −20) are probably the same crossing. Do not place two.
6. **"Pale" vs "white":** "pale" centre lines are recorded as white/pale. No yellow centre line is recorded anywhere.
7. **Overall marking split:** of all marking records, 54 are marked, 62 unmarked and 35 unknown.
8. **Positions and sides:**
   - Positions are camera positions, not feature pivots.
   - Footpath sides could be resolved for 76 of 278 side statements (40 left, 36 right, 5 both). 29 are ambiguous and 168 are unknown, mostly because no side was stated or the heading was missing.
   - Camera headings of 0/90/180/270 may be URL defaults.
9. **Off-network records:** 7 sites lie more than 50 m from any modelled road (far west around −5400, −2180, and a southeast crossing at 3058, −2829). They are kept but labelled "off-network".
