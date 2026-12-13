from PIL import Image
import os
src = Image.open("icon.png").convert("RGBA")
# make logo square on white
def square(img, size, scale):
    canvas = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    w, h = img.size
    k = (size * scale) / max(w, h)
    nw, nh = int(w * k), int(h * k)
    r = img.resize((nw, nh), Image.LANCZOS)
    canvas.paste(r, ((size - nw) // 2, (size - nh) // 2), r)
    return canvas
base = "android/app/src/main/res/"
legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
fore = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
for d, s in legacy.items():
    p = base + "mipmap-" + d + "/"
    os.makedirs(p, exist_ok=True)
    im = square(src, s, 0.86).convert("RGB")
    im.save(p + "ic_launcher.png"); im.save(p + "ic_launcher_round.png")
for d, s in fore.items():
    p = base + "mipmap-" + d + "/"
    # transparent foreground, logo inside the safe zone (about 58%)
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    w, h = src.size
    k = (s * 0.58) / max(w, h)
    r = src.resize((int(w * k), int(h * k)), Image.LANCZOS)
    canvas.paste(r, ((s - r.size[0]) // 2, (s - r.size[1]) // 2), r)
    canvas.save(p + "ic_launcher_foreground.png")
print("icons done")
