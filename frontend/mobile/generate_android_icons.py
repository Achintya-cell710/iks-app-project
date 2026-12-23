from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "android"
RES = ANDROID / "app" / "src" / "main" / "res"
SOURCE = Path(__file__).with_name("icon.svg")
FOREGROUND = Path(__file__).with_name("icon-foreground.svg")
ANDROID_NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID_NS)

# Legacy launcher assets for pre-adaptive-icon Android launchers.
for density, size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    folder = RES / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(url=str(SOURCE), write_to=str(folder / "ic_launcher.png"), output_width=size, output_height=size)
    round_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
      <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#FFE89A"/><stop offset=".48" stop-color="#E8B84F"/><stop offset="1" stop-color="#C98B25"/></linearGradient></defs>
      <circle cx="512" cy="512" r="512" fill="#080B1B"/>
      <path d="M170 512 Q512 215 854 512 Q512 809 170 512Z" fill="none" stroke="url(#g)" stroke-width="48" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="512" cy="512" r="112" fill="url(#g)"/><circle cx="512" cy="512" r="43" fill="#080B1B"/>
    </svg>"""
    cairosvg.svg2png(bytestring=round_svg.encode(), write_to=str(folder / "ic_launcher_round.png"), output_width=size, output_height=size)

# Adaptive foreground includes generous mask-safe margins.
drawable = RES / "drawable"
drawable.mkdir(parents=True, exist_ok=True)
cairosvg.svg2png(url=str(FOREGROUND), write_to=str(drawable / "ic_launcher_foreground.png"), output_width=432, output_height=432)

adaptive = RES / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (adaptive / name).write_text(
        '<?xml version="1.0" encoding="utf-8"?>\\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\\n'
        '  <background android:drawable="@color/kd_launcher_background"/>\\n'
        '  <foreground android:drawable="@drawable/ic_launcher_foreground"/>\\n'
        '</adaptive-icon>\\n', encoding="utf-8")

values = RES / "values"
values.mkdir(parents=True, exist_ok=True)
(values / "kaladrishti_icon_colors.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\\n<resources><color name="kd_launcher_background">#080B1B</color></resources>\\n',
    encoding="utf-8")

# Make the manifest explicitly reference the generated launcher resources.
manifest = ANDROID / "app" / "src" / "main" / "AndroidManifest.xml"
tree = ET.parse(manifest)
application = tree.getroot().find("application")
if application is None:
    raise RuntimeError("Android manifest has no application element")
application.set(f"{{{ANDROID_NS}}}icon", "@mipmap/ic_launcher")
application.set(f"{{{ANDROID_NS}}}roundIcon", "@mipmap/ic_launcher_round")
tree.write(manifest, encoding="utf-8", xml_declaration=True)

print("Generated and wired KalaDrishti adaptive and legacy launcher icons.")
