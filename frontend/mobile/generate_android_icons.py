from io import BytesIO
from pathlib import Path
import xml.etree.ElementTree as ET

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "android"
RES = ANDROID / "app" / "src" / "main" / "res"
SOURCE = Path(__file__).with_name("icon-full-logo.svg")
ANDROID_NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID_NS)

if not SOURCE.is_file():
    raise FileNotFoundError(f"Approved KalaDrishti SVG not found: {SOURCE}")

# Render the scalable full-logo artwork at high resolution, then downsample
# with Lanczos for crisp launcher icons at every Android density.
png = cairosvg.svg2png(url=str(SOURCE), output_width=1024, output_height=1024)
logo = Image.open(BytesIO(png)).convert("RGBA")
if logo.size != (1024, 1024):
    raise RuntimeError(f"Unexpected logo dimensions: {logo.size}")

for density, size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    folder = RES / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    icon = logo.resize((size, size), Image.Resampling.LANCZOS)
    icon.save(folder / "ic_launcher.png", optimize=True)
    icon.save(folder / "ic_launcher_round.png", optimize=True)

drawable = RES / "drawable"
drawable.mkdir(parents=True, exist_ok=True)
logo.resize((432, 432), Image.Resampling.LANCZOS).save(
    drawable / "ic_launcher_foreground.png", optimize=True
)

adaptive = RES / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (adaptive / name).write_text(
        '<?xml version="1.0" encoding="utf-8"?>\\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\\n'
        '  <background android:drawable="@color/kd_launcher_background"/>\\n'
        '  <foreground android:drawable="@drawable/ic_launcher_foreground"/>\\n'
        '</adaptive-icon>\\n', encoding="utf-8"
    )

values = RES / "values"
values.mkdir(parents=True, exist_ok=True)
(values / "kaladrishti_icon_colors.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\\n'
    '<resources><color name="kd_launcher_background">#080B1B</color></resources>\\n',
    encoding="utf-8"
)

manifest = ANDROID / "app" / "src" / "main" / "AndroidManifest.xml"
tree = ET.parse(manifest)
application = tree.getroot().find("application")
if application is None:
    raise RuntimeError("Android manifest has no application element")
application.set(f"{{{ANDROID_NS}}}icon", "@mipmap/ic_launcher")
application.set(f"{{{ANDROID_NS}}}roundIcon", "@mipmap/ic_launcher_round")
tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Generated Android launcher icons from the KalaDrishti SVG.")
