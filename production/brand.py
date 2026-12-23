"""Channel logo and banner for Tinkumelon, from the episode art. Usage: python production/brand.py"""
from PIL import Image
import render as r

out = r.ROOT / "brand"
out.mkdir(exist_ok=True)

logo = Image.new("RGBA", (800, 800), (255, 214, 92, 255))
r.put(logo, r.friend(0), 270, 330, 1.45)
r.put(logo, r.friend(1), 545, 350, 1.35)
r.text(logo, "Tinkumelon", 400, 610, 100)
logo.convert("RGB").save(out / "logo-800.png")

# YouTube crops banners; everything important stays inside the central 1546x423 area.
banner = r.background(2560, 1440).copy()
r.put(banner, r.friend(0), 625, 720, 0.74)
r.put(banner, r.friend(1), 1935, 735, 0.74)
r.text(banner, "Tinkumelon", 1280, 670, 190, (255, 232, 110))
r.text(banner, "Count, play and learn with Pinku & Tinku", 1280, 830, 52)
banner.convert("RGB").save(out / "banner-2560x1440.png")
