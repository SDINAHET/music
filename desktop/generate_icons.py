"""Generate platform app icons from one original vector-like Pillow drawing.
Run on the build runner (Python + Pillow), before PyInstaller.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "desktop" / "assets"
OUT.mkdir(parents=True, exist_ok=True)
S = 1024
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
# Rounded dark tile, cyan rim, vinyl record and musical note.
d.rounded_rectangle((40, 40, 984, 984), radius=220, fill=(23, 31, 44, 255), outline=(79, 195, 234, 255), width=26)
d.ellipse((185, 225, 815, 855), fill=(40, 47, 63, 255), outline=(88, 125, 150, 255), width=16)
for r in (245, 300, 360):
    d.arc((500-r, 540-r, 500+r, 540+r), 10, 290, fill=(62, 76, 96, 255), width=10)
d.ellipse((435, 475, 565, 605), fill=(79, 195, 234, 255))
d.ellipse((463, 503, 537, 577), fill=(23, 31, 44, 255))
# Two-note music symbol, blue-white for small sizes.
d.polygon([(575, 240), (774, 195), (774, 515), (735, 530), (735, 278), (610, 308), (610, 630), (575, 630)], fill=(229, 248, 255, 255))
d.ellipse((475, 601, 611, 693), fill=(229, 248, 255, 255))
d.ellipse((637, 493, 774, 585), fill=(229, 248, 255, 255))
im.save(OUT / "music-manager.png")
im.save(OUT / "music-manager.ico", format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

if sys.platform == "darwin":
    iconset = OUT / "music-manager.iconset"
    iconset.mkdir(exist_ok=True)
    for logical in (16, 32, 128, 256, 512):
        for factor in (1, 2):
            pixels = logical * factor
            suffix = "@2x" if factor == 2 else ""
            im.resize((pixels, pixels), Image.Resampling.LANCZOS).save(iconset / f"icon_{logical}x{logical}{suffix}.png")
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(OUT / "music-manager.icns")], check=True)

print(f"Generated platform icons in {OUT}")
