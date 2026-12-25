LAMPS OF A NEW VEHICLE TYPE (about 20 minutes, no change in the shader)

The glass of the model itself lights up. For that the game only needs the outlines of the lamps, seen straight from the front and from behind.
The model must have x ahead, y up, z to the right, in metres, and stand on y = 0. Nothing has to be marked in the model file.

1. Pictures with a ruler (right half of the vehicle; numbers = cm from the middle and cm above the road):
     PORT=<yours> timeout 200 node tools/lamps/ortho.mjs build/o NewType
   It writes build/o/NewType.jpg, front left, back right.
2. Read the corners from the picture and add an entry to src/lampshapes.json. The name is the TYPE (a type that uses the model of another one goes into ALIAS in src/lampglass.js).
     "NewType":{"warm":0.9,"pow":0.8,"paint":0,"x":[1.35,1.4],
       "f":[["L",32.7,51,55.4,51,55.4,66.8,32.7,66.8],["B",[60,62,4,4]]],
       "r":[["T",...],["B",...],["R",...]]}
   Front:  L low beam   H high beam   B indicator   P housing, side lamp, fog lamp (glows only a little)
   Behind: T tail and brake   B indicator   R reverse
   A shape is a list of corners side,height,side,height... or [[side, height, half width, half height]] for a round one (add ,-1 for the lower half only).
   Only the right half: the left one is its mirror. A lamp in the middle (two-wheelers) starts at side 0.
   Later shapes cover earlier ones: first the whole housing (P or T), then what lies in it.
   x      how far from the middle (metres) a face must be, front and back, to count: a little less than where the lamp glass ends. Keeps seats and wheels dark.
   warm   0 = white LED ... 1 = old yellow bulb.   pow  brightness, 1 = a normal car, 0.6 = a motorbike.
   paint  1 when the model has no picture of a lamp there (plain grey or black): the reflector is then drawn from the outline. 0 = the model's own picture stays.
3. src/lampspots.json: "NewType":{"f":[side,up,ahead],"r":[side,up,behind]} in metres, the middle of the head lamp and of the tail lamp: for the beam on the road, and the point of light far away. tools/lamps/spots.mjs NewType measures it from the outlines (look at the numbers it prints).
4. Look at it, traffic (0) and the player's own (1), on / off, night / day:
     PORT=<yours> timeout 200 node tools/lamps/sheet.mjs build/new.jpg NewType q=high 20.5:4:0:f,20.5:4:1:f,20.5:4:1:r,20.5:4:29:r,12:4:0:f,12:4:0:r 01
   (time : metres : lamps : side. Lamps are added up: 1 low 2 high 4 brake 8 left 16 right 32 reverse 64 right lamp broken 128 left broken. FOV=13 looks closer.)
   Ask: does the light fill exactly the glass? Is anything lit beside it? Does a number plate cover it (src/plates.js)?
5. PORT=<yours> timeout 200 node tools/nightcars.mjs   no light without a body.
6. For the PC version: node tools/lamps/masks.mjs build/pc/lamps
