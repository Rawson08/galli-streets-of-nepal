# Moves

- Universal Animation Library 1 and 2 (Standard) by Quaternius, CC0 1.0: https://quaternius.com. Used, worked out again for our own figure by tools/moves_bake.mjs: walk, jog, sprint (back and arms), landing, roll, slide, knocked back, getting up, kneeling repair, sitting down, sitting, folded arms. For the people in the street, by tools/moves_people.mjs: folded arms, standing talk, sitting talk (upper body).
- 100STYLE dataset by Ian Mason, Sebastian Starke and Taku Komura, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/): https://zenodo.org/records/8127870. Used for people in the street (walks of an old man, tired, hurried, heavy, on the phone, load on the head or shoulder, strolling, hands in pockets; standing, leaning, squatting). Changed: single cycles cut out, put on our own figures, feet planted, some arms and backs posed again (tools/walks_bake.mjs).
- Mesh2Motion animations by Scott Petrovic and others, CC0 1.0: https://github.com/Mesh2Motion/mesh2motion-app. Used for people in the street: woman with a bag, child, walking with the phone in the hand, talking, listening.
- All other poses and moves on foot (src/moves) were written for this game, on the Rocketbox figure credited in credits_people.md.

The .glb files of the two packs are not in this repository. To bake again: `node tools/moves_bake.mjs <UAL1_Standard.glb> <UAL2_Standard.glb> public/data/moves.bin` and `node tools/moves_people.mjs <UAL1_Standard.glb> <UAL2_Standard.glb>`.
The street walks: `node tools/walks_bake.mjs <style100 folder> <mesh2motion folder>`, after the two tools that write public/data/c/clips.bin. `node tools/walks_check.mjs` measures how far their feet slide.
