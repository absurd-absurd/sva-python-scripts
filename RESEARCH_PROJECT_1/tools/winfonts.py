"""Find a Windows font by its Windows file name, on Windows or on a Mac.

    from winfonts import font_path
    ImageFont.truetype(font_path("arialbd.ttf"), 18)

On Windows this returns C:/Windows/Fonts/<name>, the same file as before. On a Mac it returns the same
font from the Mac's font folders (Arial, Georgia, Courier New and Times New Roman come with macOS).
Century Gothic does not: on a Mac, open Font Book, search "Century Gothic" and click Download
(or install Microsoft Office, which brings it).
"""
import glob
import os

WINDOWS_FONTS = r"C:/Windows/Fonts"
MAC_NAMES = {
    "arial.ttf": ["Arial.ttf"], "arialbd.ttf": ["Arial Bold.ttf"], "ariblk.ttf": ["Arial Black.ttf"],
    "georgia.ttf": ["Georgia.ttf"], "georgiab.ttf": ["Georgia Bold.ttf"],
    "cour.ttf": ["Courier New.ttf"], "courbd.ttf": ["Courier New Bold.ttf"],
    "times.ttf": ["Times New Roman.ttf"], "timesbd.ttf": ["Times New Roman Bold.ttf"],
    "gothic.ttf": ["GOTHIC.TTF", "Century Gothic.ttf", "CenturyGothic.ttf"],
}
MAC_FOLDERS = ["/System/Library/Fonts/Supplemental", "/Library/Fonts", os.path.expanduser("~/Library/Fonts"),
               "/Applications/Microsoft Word.app/Contents/Resources/DFonts"]


def font_path(name):
    win = os.path.join(WINDOWS_FONTS, name)
    if os.path.exists(win):
        return win
    names = MAC_NAMES.get(name.lower(), [name])
    for folder in MAC_FOLDERS:
        for n in names:
            p = os.path.join(folder, n)
            if os.path.exists(p):
                return p
    for n in names:   # fonts downloaded in Font Book live in macOS's asset folders
        hits = glob.glob("/System/Library/AssetsV2/com_apple_MobileAsset_Font*/**/" + n, recursive=True)
        if hits:
            return hits[0]
    raise FileNotFoundError("font %s not found (looked in %s and the Mac font folders for %s). "
                            "See RESEARCH_PROJECT_1/tools/winfonts.py." % (name, WINDOWS_FONTS, ", ".join(names)))
