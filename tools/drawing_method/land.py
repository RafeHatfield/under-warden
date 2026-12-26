"""Write the fifteen stand-ins as tiles 9940 to 9958. Re-import in Godot afterwards.

    python3 tools/drawing_method/land.py
Per tile: <id>.png (front and top), <id>_side.png (right side), <id>_contact.png (shade at the foot).
"""
from objects import *
A = ROOT + "/src/Presentation/assets/tier1_ashlar/tier1_ashlar_"

i = 9940
for n, f, s in finished():
    H, W = f.shape[:2]; first = i
    for r in range(0, H, 32):
        for c in range(0, W, 32):
            Image.fromarray(f[r:r + 32, c:c + 32]).save(f"{A}{i}.png")
            if s[r:r + 32, c:c + 32, 3].any(): Image.fromarray(s[r:r + 32, c:c + 32]).save(f"{A}{i}_side.png")
            i += 1
    if n != "banner":                                   # hung on the wall: it never meets the floor
        k = contact(np.maximum(f[..., 3], s[..., 3]) > 10)[H - 32:]
        Image.fromarray(k).save(f"{A}{i - W // 32}_contact.png")
    print(n, list(range(first, i)))
