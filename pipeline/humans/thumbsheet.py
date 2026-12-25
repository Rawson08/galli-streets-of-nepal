# Contact sheet of MakeHuman asset thumbnails (headless Blender, numpy): blender -b --python thumbsheet.py -- <subdir> <out.png> [names...]
import bpy, sys, os
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:]
sub, out = argv[0], argv[1]
names = argv[2:]
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender_user", "extensions", ".user", "user_default", "mpfb", "data", sub)
if not names:
    names = sorted(os.listdir(D))
C = 160
cols = 8
rows = (len(names) + cols - 1) // cols
sheet = np.zeros((rows * C, cols * C, 4), dtype=np.float32)
sheet[..., 3] = 1
for i, n in enumerate(names):
    d = os.path.join(D, n)
    th = [f for f in os.listdir(d) if f.endswith(".thumb") or f.endswith(".png")] if os.path.isdir(d) else []
    th = sorted(th, key=lambda f: (not f.endswith(".thumb"), f))
    if not th:
        continue
    try:
        img = bpy.data.images.load(os.path.join(d, th[0]))
        img.scale(C, C)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(C, C, 4)
    except Exception as e:
        print("skip", n, e)
        continue
    r, c = i // cols, i % cols
    y0 = (rows - 1 - r) * C
    sheet[y0:y0 + C, c * C:(c + 1) * C] = px
    print(i, n)
im = bpy.data.images.new("sheet", cols * C, rows * C, alpha=True)
im.pixels = sheet.ravel()
im.filepath_raw = out
im.file_format = 'PNG'
im.save()
print("SHEET", out)
