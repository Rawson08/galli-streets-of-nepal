# Landmarks: what is ours and what is not

| What | Author | Link | Licence | Changes |
|---|---|---|---|---|
| Statue and washing figures (Male_Adult_07, 08, 10, 17, Female_Adult_05, 09) | Microsoft, Rocketbox avatar library | https://github.com/microsoft/Microsoft-Rocketbox | MIT | posed in Blender, thinned to about 1,500 triangles, own colours, own hats, coats and weapons, baked into `public/data/h` |

Everything else in `public/data/h` is our own: the shapes (`tools/landmarks/*.py`), the picture sheet with signs, shop shelves, plants and flags (`tools/bake_landmarks_print.mjs`) and the shade. Shop and school names are made up. The wall, road and grass pictures are the ones the town already uses (see CREDITS.html). Street View and news photos were only looked at, never copied.

Shop names, kinds, colours and places on Amarpath, Traffic Chowk, the mosque, the Buddha garden and the red temple were written down by hand while looking at Google Street View (facts only, docs/streetview_butwal.json). No Street View picture, logo or brand artwork is in the game.

Boards of the real shops on the ordinary houses (shopsigns.webp): drawn by tools/bake_shop_signs.mjs in plain letters from docs/streetview_butwal.json. No logos, no pictures.

"Greater Nepal" pictures (walls, cloth, boards, posters, flags, stickers; `tools/bake_greater.mjs`): our own drawings. Outline (`tools/greater/outline.json`): borders of today from Natural Earth 1:50m (public domain, https://www.naturalearthdata.com); between them drawn by hand and simplified: the Sutlej, the foot of the hills to the Mahakali and the Teesta, the land held for a short time before the Sugauli Treaty of 1816, as told in the articles "Greater Nepal" and "Treaty of Sugauli" on Wikipedia. A picture on a wall, not an exact map.
