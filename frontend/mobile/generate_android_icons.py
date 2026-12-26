from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "android"
RES = ANDROID / "app" / "src" / "main" / "res"
SOURCE = Path(__file__).with_name("icon-full-logo.jpg")
ANDROID_NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID_NS)

# Use the approved production logo artwork for every launcher density.
logo = Image.open(SOURCE).convert("RGBA")
for density, size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    folder = RES / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    icon = logo.resize((size, size), Image.Resampling.LANCZOS)
    icon.save(folder / "ic_launcher.png", optimize=True)
    icon.save(folder / "ic_launcher_round.png", optimize=True)

# Android adaptive foreground uses the supplied full-bleed square logo.
drawable = RES / "drawable"
drawable.mkdir(parents=True, exist_ok=True)
logo.resize((432, 432), Image.Resampling.LANCZOS).save(drawable / "ic_launcher_foreground.png", optimize=True)

adaptive = RES / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (adaptive / name).write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '  <background android:drawable="@color/kd_launcher_background"/>\n'
        '  <foreground android:drawable="@drawable/ic_launcher_foreground"/>\n'
        '</adaptive-icon>\n', encoding="utf-8")

values = RES / "values"
values.mkdir(parents=True, exist_ok=True)
(values / "kaladrishti_icon_colors.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources><color name="kd_launcher_background">#0C001D</color></resources>\n',
    encoding="utf-8")

manifest = ANDROID / "app" / "src" / "main" / "AndroidManifest.xml"
tree = ET.parse(manifest)
application = tree.getroot().find("application")
if application is None:
    raise RuntimeError("Android manifest has no application element")
application.set(f"{{{ANDROID_NS}}}icon", "@mipmap/ic_launcher")
application.set(f"{{{ANDROID_NS}}}roundIcon", "@mipmap/ic_launcher_round")
tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Generated Android launcher icons from the approved KalaDrishti logo.")
