"""Watermark photos, two ways.

For every photo given (and its thumb/ copy, if it has one):

1. Writes a sibling `<name>.wm.webp`: the photo with "TEGUH PERINTIS"
   repeated diagonally across it. The site lays this copy over the shown
   photo, invisible (see src/components/ui/ProtectedImage.tsx), so "Save
   image as", "Open image in new tab", long-press save and drag all give it.
2. Overwrites the photo itself with a small see-through TP mark in the
   bottom-right corner, so a screenshot of the page still carries the logo.

Both files get copyright XMP (creator, credit, rights) for Google Images.

NOT idempotent: run it once per photo, on a clean export. Usage, from the
repo root:

    python3 scripts/watermark.py public/images/projects/<slug>/project-NN-NN.webp ...

Service card photos are shown cropped top and bottom (object-cover in a
short, wide box), so run them with --raise, which lifts the corner mark clear
of that crop:

    python3 scripts/watermark.py --raise public/images/services/service-*.webp

Needs Pillow and webpmux (brew install webp).
"""

import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "assets/fonts/Poppins-Bold.ttf"
LOGO = Image.open("public/images/logo-mark-white.png").convert("RGBA")
TEXT = "TEGUH PERINTIS"
OPACITY = 0.22  # the white text
SHADOW = 0.12  # a dark outline so it also reads on white roofs and skies
ANGLE = 30
XMP = """<?xpacket begin='﻿' id='W5M0MpCehiHzreSzNTczkc9d'?>
<x:xmpmeta xmlns:x='adobe:ns:meta/'><rdf:RDF xmlns:rdf='http://www.w3.org/1999/02/22-rdf-syntax-ns#'>
<rdf:Description rdf:about='' xmlns:dc='http://purl.org/dc/elements/1.1/' xmlns:photoshop='http://ns.adobe.com/photoshop/1.0/' xmlns:xmpRights='http://ns.adobe.com/xap/1.0/rights/'>
<dc:creator><rdf:Seq><rdf:li>Teguh Perintis Sdn. Bhd.</rdf:li></rdf:Seq></dc:creator>
<photoshop:Credit>Teguh Perintis Sdn. Bhd.</photoshop:Credit>
<dc:rights><rdf:Alt><rdf:li xml:lang='x-default'>&#169; Teguh Perintis Sdn. Bhd. All rights reserved.</rdf:li></rdf:Alt></dc:rights>
<xmpRights:Marked>True</xmpRights:Marked>
<xmpRights:WebStatement>https://teguhperintis.com/contact</xmpRights:WebStatement>
</rdf:Description></rdf:RDF></x:xmpmeta>
<?xpacket end='w'?>"""


def wm_path(path):
    return path[: -len(".webp")] + ".wm.webp"


def watermarked(photo):
    """The photo with TEXT tiled diagonally across it."""
    w, h = photo.size
    size = max(12, round(max(w, h) * 0.04))
    font = ImageFont.truetype(FONT, size)
    tw = round(font.getlength(TEXT))
    step_x, step_y = tw + size * 3, size * 4

    # Draw on a square big enough to cover the photo at any rotation.
    side = math.ceil(math.hypot(w, h)) + step_x
    layer = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for row, y in enumerate(range(0, side, step_y)):
        offset = (row % 2) * step_x // 2  # stagger alternate rows
        for x in range(-step_x + offset, side, step_x):
            draw.text(
                (x, y),
                TEXT,
                font=font,
                fill=(255, 255, 255, round(255 * OPACITY)),
                stroke_width=max(1, size // 18),
                stroke_fill=(0, 0, 0, round(255 * SHADOW)),
            )
    layer = layer.rotate(ANGLE, resample=Image.BICUBIC)
    left, top = (side - w) // 2, (side - h) // 2
    out = photo.convert("RGBA")
    out.alpha_composite(layer.crop((left, top, left + w, top + h)))
    return out.convert("RGB")


def cornered(photo, raise_mark=False):
    """The photo with the TP mark and name, see-through, bottom right."""
    w, h = photo.size
    hgt = max(14, min(40, round(min(w, h) * 0.045)))
    logo = LOGO.resize((round(LOGO.width * hgt / LOGO.height), hgt), Image.LANCZOS)
    font = ImageFont.truetype(FONT, round(hgt * 0.62))
    name = "Teguh Perintis"
    gap = round(hgt * 0.3)
    sprite = Image.new("RGBA", (logo.width + gap + round(font.getlength(name)), hgt), (0, 0, 0, 0))
    sprite.alpha_composite(logo, (0, 0))
    ImageDraw.Draw(sprite).text(
        (logo.width + gap, hgt / 2), name, font=font, fill=(255, 255, 255, 255), anchor="lm"
    )
    alpha = sprite.getchannel("A").point(lambda v: round(v * 0.7))
    sprite.putalpha(alpha)

    pad = 4
    mark = Image.new("RGBA", (sprite.width + 2 * pad, sprite.height + 2 * pad), (0, 0, 0, 0))
    shadow_alpha = Image.new("L", mark.size, 0)
    shadow_alpha.paste(alpha.point(lambda v: round(v * 0.65)), (pad, pad + 1))
    shadow = Image.new("RGBA", mark.size, (0, 0, 0, 0))
    shadow.putalpha(shadow_alpha.filter(ImageFilter.GaussianBlur(2)))
    mark.alpha_composite(shadow)
    mark.alpha_composite(sprite, (pad, pad))

    margin = round(hgt * 0.7)
    bottom = max(margin, round(h * 0.16)) if raise_mark else margin
    out = photo.convert("RGBA")
    out.alpha_composite(mark, (w - mark.width - margin, h - mark.height - bottom))
    return out.convert("RGB")


def save_webp(img, path):
    img.save(path, "WEBP", quality=74, method=6)
    with tempfile.NamedTemporaryFile("w", suffix=".xmp", delete=False) as f:
        f.write(XMP)
    try:
        subprocess.run(
            ["webpmux", "-set", "xmp", f.name, path, "-o", path], check=True, capture_output=True
        )
    finally:
        os.unlink(f.name)


def process(path, raise_mark=False):
    thumb = os.path.join(os.path.dirname(path), "thumb", os.path.basename(path))
    for file in [path] + ([thumb] if os.path.exists(thumb) else []):
        photo = Image.open(file).convert("RGB")
        save_webp(watermarked(photo), wm_path(file))
        save_webp(cornered(photo, raise_mark), file)


if __name__ == "__main__":
    args = sys.argv[1:]
    raise_mark = "--raise" in args
    for p in (a for a in args if a != "--raise"):
        process(p, raise_mark)
        print("ok", p)
