from pathlib import Path
import cairosvg

ROOT = Path(__file__).resolve().parents[1]
ANDROID_RES = ROOT / "android" / "app" / "src" / "main" / "res"
SOURCE = Path(__file__).with_name("icon.svg")
FOREGROUND = Path(__file__).with_name("icon-foreground.svg")

# Legacy launcher icons for Android 7 and earlier.
for density, size in {
    "mdpi": 48,
    "hdpi": 72,
    "xhdpi": 96,
    "xxhdpi": 144,
    "xxxhdpi": 192,
}.items():
    target = ANDROID_RES / f"mipmap-{density}" / "ic_launcher.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(url=str(SOURCE), write_to=str(target), output_width=size, output_height=size)
    round_target = target.with_name("ic_launcher_round.png")
    round_target.write_bytes(target.read_bytes())

# Adaptive launcher icon foreground. Android applies the device's icon mask.
drawable = ANDROID_RES / "drawable"
drawable.mkdir(parents=True, exist_ok=True)
cairosvg.svg2png(url=str(FOREGROUND), write_to=str(drawable / "ic_launcher_foreground.png"), output_width=432, output_height=432)

adaptive = ANDROID_RES / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (adaptive / name).write_text(
        '<?xml version="1.0" encoding="utf-8"?>\\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\\n'
        '    <background android:drawable="@color/kd_launcher_background" />\\n'
        '    <foreground android:drawable="@drawable/ic_launcher_foreground" />\\n'
        '</adaptive-icon>\\n',
        encoding="utf-8",
    )

values = ANDROID_RES / "values"
values.mkdir(parents=True, exist_ok=True)
(values / "kaladrishti_icon_colors.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\\n'
    '<resources><color name="kd_launcher_background">#080B1B</color></resources>\\n',
    encoding="utf-8",
)
print("Installed KalaDrishti golden-eye launcher icons.")
