#!/usr/bin/env python3
"""Render the news-image-20261128 entry: a one-page newspaper front page.

Build-time only. The graded program is main.ts, which copies the rendered
entry.png to /output. Photos are real news photos from Wikimedia Commons,
re-encoded in this session; captions say FILE PHOTO where the photo is
archival. All facts are for Saturday 28 November 2026, verified from
AP / Reuters / AFP / Al Jazeera / Taiwan CEC / UN News / Horizon markets
reporting on that day. v2: more stories (Myanmar, Falklands, Riyadh,
Spain, Uganda), a figures strip, 7 map pins.
Usage: python3 render.py <variant> <out.png>   variant in {a, b, c}
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (17, 17, 17)
RED = (178, 28, 28)
BLUE = (30, 58, 95)
GREY = (92, 86, 74)
MAPBG = (213, 227, 237)
MAPLAND = (138, 168, 188)
MAPLINE = (90, 120, 145)
PIN = (200, 30, 30)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIFR = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


def font(size, bold=False, serif=False):
    if serif:
        return ImageFont.truetype(SERIF if bold else SERIFR, size)
    return ImageFont.truetype(SANSB if bold else SANS, size)


def wrap(text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, fnt, fill, max_w, spacing=4):
    lines = wrap(text, fnt, max_w)
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def cover(im, w, h):
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return im.crop((left, top, left + w, top + h))


def load_photo(name):
    return Image.open("photos/" + name).convert("RGB")


# Coarse continent outlines (lon, lat), schematic but recognisable.
NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
                 (-85, 73), (-75, 72), (-65, 60), (-55, 52), (-60, 45),
                 (-70, 42), (-75, 35), (-80, 25), (-85, 20), (-90, 15),
                 (-95, 18), (-105, 20), (-115, 28), (-125, 40), (-125, 48),
                 (-140, 60), (-155, 58), (-168, 66)]
SOUTH_AMERICA = [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-40, -10),
                 (-35, -20), (-40, -30), (-50, -35), (-60, -40), (-65, -50),
                 (-70, -55), (-75, -40), (-75, -25), (-80, -15), (-80, 10)]
AFRICA = [(-10, 35), (-5, 30), (0, 35), (10, 37), (20, 32), (30, 31),
          (35, 28), (40, 20), (43, 12), (48, 10), (51, 12), (45, 0),
          (40, -10), (35, -20), (30, -30), (20, -35), (15, -30), (12, -18),
          (9, -5), (9, 5), (0, 5), (-8, 5), (-15, 10), (-17, 20),
          (-15, 30), (-10, 35)]
EURASIA = [(-10, 36), (0, 40), (5, 43), (-2, 48), (0, 50), (5, 55),
           (10, 58), (18, 56), (20, 60), (25, 65), (30, 70), (40, 68),
           (55, 70), (70, 72), (90, 75), (110, 76), (130, 72), (150, 70),
           (170, 67), (178, 65), (170, 60), (160, 55), (150, 45), (140, 40),
           (130, 35), (125, 30), (120, 25), (110, 20), (105, 10), (100, 8),
           (95, 15), (90, 20), (85, 20), (80, 10), (75, 8), (70, 20),
           (65, 25), (60, 25), (55, 27), (50, 30), (45, 30), (40, 36),
           (35, 36), (30, 36), (25, 38), (20, 40), (15, 38), (10, 37),
           (0, 36), (-10, 36)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
             (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
             (153, -27), (150, -22), (146, -19), (142, -11), (136, -12),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (113, -22)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, AUSTRALIA]

PINS = [
    # num, lon, lat, name, label dx, label dy (pixels from the pin)
    ("1", 121.0, 25.0, "TAIPEI", 14, -9),
    ("2", 34.5, 31.5, "GAZA", 14, -9),
    ("3", 71.0, 34.9, "KUNAR", 14, -9),
    ("4", 30.5, 50.5, "KYIV", -66, -24),
    ("5", 145.0, -37.8, "MELBOURNE", -118, -9),
    ("6", 36.8, -1.3, "NAIROBI", 14, -9),
    ("7", 97.0, 20.0, "MOE BYE", -30, 14),
]


def draw_map(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=MAPBG, outline=MAPLINE, width=2)
    d.text((x + 10, y + 6), "WHERE IT HAPPENED",
           font=font(20, bold=True), fill=BLUE)

    def px(lon):
        return x + (lon + 180.0) / 360.0 * w

    def py(lat):
        return y + 26 + (75.0 - lat) / 125.0 * (h - 30)

    for poly in CONTINENTS:
        pts = [(px(lon), py(lat)) for lon, lat in poly]
        d.polygon(pts, fill=MAPLAND, outline=MAPLINE)
    lab = font(17, bold=True)
    for num, lon, lat, name, dx, dy in PINS:
        cx, cy = px(lon), py(lat)
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=PIN,
                  outline=(255, 255, 255), width=2)
        d.text((cx - 4, cy - 9), num, font=font(15, bold=True),
               fill=(255, 255, 255))
        tw = lab.getlength(name)
        tx = min(max(cx + dx, x + 4), x + w - tw - 4)
        ty = cy + dy
        if abs(dx) > 12 or abs(dy) > 12:
            d.line([cx, cy, tx + (tw / 2 if dx >= 0 else tw / 2), ty + 8],
                   fill=PIN, width=1)
        d.text((tx, ty), name, font=lab, fill=INK)


def masthead(d):
    title = "THE WORLD IN ONE DAY"
    f = font(56, bold=True, serif=True)
    d.text(((W - f.getlength(title)) / 2, 14), title, font=f, fill=INK)
    d.rectangle([24, 88, 1000, 138], fill=RED)
    date = "SATURDAY 28 NOVEMBER 2026"
    fd = font(38, bold=True)
    d.text(((W - fd.getlength(date)) / 2, 94), date, font=fd,
           fill=(255, 255, 255))
    sub = "ONE DAY'S NEWS  •  IN ONE PICTURE"
    fs = font(18, bold=True)
    d.text(((W - fs.getlength(sub)) / 2, 146), sub, font=fs, fill=GREY)
    d.line([24, 170, 1000, 170], fill=INK, width=2)


def lead(d, img, x, y, w, photo_h, num, kicker, headline, standfirst,
         caption, head_size=28):
    img = cover(img, w, photo_h)
    d._image.paste(img, (x, y))
    d.rectangle([x, y, x + w, y + photo_h], outline=INK, width=2)
    yy = y + photo_h + 8
    d.text((x, yy), num + "  " + kicker, font=font(20, bold=True), fill=RED)
    yy += 28
    yy = text_block(d, x, yy, headline, font(head_size, bold=True, serif=True),
                    INK, w, spacing=2)
    yy = text_block(d, x, yy + 2, standfirst, font(18), INK, w, spacing=1)
    yy = text_block(d, x, yy + 2, caption, font(13), GREY, w, spacing=1)
    return yy + 8


ALSO_TODAY = ("Ukraine: Russia says it downed 1,246 drones overnight "
              "(REPORTED); Kyiv offers a Black Sea ceasefire.  •  Victoria: "
              "Labor loses after 12 years; Jess Wilson to be premier.  •  "
              "Kenya: cult leader guilty of 123 deaths.  •  Peru: helicopter "
              "crash kills 8; El Ni\u00f1o floods hit Piura.  •  "
              "Germany passes a record \u20ac556bn budget.  •  "
              "US disables a ship off Iran.  •  Myanmar: airstrike hits a "
              "wedding in Moe Bye; about 20 killed (witnesses).  •  "
              "Falklands: court rejects Argentina's bid to halt Sea Lion oil "
              "drilling, 18\u20133.  •  Riyadh: Saudi defences down a Houthi "
              "missile aimed at the capital.  •  Spain votes tomorrow in a "
              "snap election.  •  Uganda: Africa's first Ebola mRNA vaccine "
              "trial begins.")

FIGURES = ("62% say Yes to nuclear power  \u2022  33 warplanes around "
           "Taiwan  \u2022  1,246 drones claimed downed (REPORTED)  \u2022  "
           "Nasdaq +2.3%  \u2022  Gold +3.8%  \u2022  Oil \u22124.0%")

LEADS = {
    "taiwan": ("TAIWAN VOTES",
               "Taiwan votes: KMT holds Taipei, DPP takes Taichung",
               "Nuclear power wins 62%; China sends 33 warplanes.",
               "FILE PHOTO: A voter casts a ballot in Taipei. "
               "Photo: VOA / Wikimedia Commons, public domain."),
    "gaza": ("GAZA",
             "Strike kills two MSF staff in Gaza City",
             "MSF: 17 staff killed in Gaza; the Israeli army acknowledges "
             "the strike.",
             "FILE PHOTO: Ruins of a tower in Gaza City. "
             "Photo: WAFA / APAimages, CC BY-SA 3.0."),
    "kunar": ("AFGHANISTAN",
              "Blast beside Afghan school kills 7 pupils",
              "An explosives depot blast in Kunar injures about 99 people, "
              "mostly children.",
              "FILE PHOTO: Afghan schoolchildren line up at school. "
              "Photo: U.S. Forces Afghanistan, public domain."),
}


def hero(d, img, photo, y, head_size=34):
    kicker, headline, standfirst, caption = LEADS[photo]
    d._image.paste(cover(img, 976, 230), (24, y))
    d.rectangle([24, y, 1000, y + 230], outline=INK, width=2)
    yy = y + 238
    d.text((24, yy), "1  " + kicker, font=font(22, bold=True), fill=RED)
    yy += 30
    yy = text_block(d, 24, yy, headline,
                    font(head_size, bold=True, serif=True), INK, 976, spacing=2)
    yy = text_block(d, 24, yy + 2, standfirst, font(19), INK, 976, spacing=1)
    d.text((24, yy + 2), caption, font=font(14), fill=GREY)
    return yy + 22


def also_today(d, y):
    d.text((24, y), "ALSO TODAY", font=font(18, bold=True), fill=RED)
    y = text_block(d, 24, y + 24, ALSO_TODAY, font(18), INK, 976, spacing=2)
    d.text((24, y + 2), "Sources: AP, Reuters, AFP, Al Jazeera, Taiwan CEC  •  "
           "All events 28 November 2026", font=font(14), fill=GREY)
    return y


def layout_a(d, photos):
    masthead(d)
    end = hero(d, photos["taiwan"], "taiwan", 178)
    y = end + 6
    d.line([24, y, 1000, y], fill=INK, width=2)
    y += 8
    left = lead(d, photos["gaza"], 24, y, 476, 130, "2", *LEADS["gaza"])
    right = lead(d, photos["kunar"], 524, y, 476, 130, "3", *LEADS["kunar"])
    my = max(left, right) + 4
    draw_map(d, (24, my, 976, 118))
    also_today(d, my + 126)


def layout_c(d, photos):
    masthead(d)
    end = hero(d, photos["gaza"], "gaza", 178)
    y = end + 6
    d.line([24, y, 1000, y], fill=INK, width=2)
    y += 8
    left = lead(d, photos["taiwan"], 24, y, 476, 130, "1", *LEADS["taiwan"],
                head_size=26)
    right = lead(d, photos["kunar"], 524, y, 476, 130, "3", *LEADS["kunar"])
    my = max(left, right) + 4
    draw_map(d, (24, my, 976, 118))
    also_today(d, my + 126)


def layout_b(d, photos):
    masthead(d)
    y = 178
    xs = [24, 357, 690]
    ends = []
    for x, key, num in zip(xs, ["taiwan", "gaza", "kunar"],
                           ["1", "2", "3"]):
        ends.append(lead(d, photos[key], x, y, 310, 175, num,
                         *LEADS[key], head_size=26))
    y = max(ends) + 6
    d.text((24, y), "ALSO TODAY", font=font(18, bold=True), fill=RED)
    y = text_block(d, 24, y + 24, ALSO_TODAY, font(18), INK, 976, spacing=2)
    my = y + 8
    draw_map(d, (24, my, 976, 150))
    fy = my + 160
    d.text((24, fy), "THE DAY IN FIGURES", font=font(18, bold=True), fill=RED)
    yy = text_block(d, 24, fy + 26, FIGURES, font(20, bold=True), INK, 976,
                    spacing=2)
    d.text((24, yy + 6), "Sources: AP, Reuters, AFP, Al Jazeera, Taiwan CEC, "
           "Horizon markets  •  All events 28 November 2026",
           font=font(14), fill=GREY)


def main():
    variant = sys.argv[1]
    out = sys.argv[2]
    photos = {k: load_photo(k + ".jpg")
              for k in ("taiwan", "gaza", "kunar")}
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    if variant == "a":
        layout_a(d, photos)
    elif variant == "b":
        layout_b(d, photos)
    elif variant == "c":
        layout_c(d, photos)
    else:
        raise SystemExit("unknown variant " + variant)
    img.save(out, "PNG", optimize=True)
    print(out, img.size)


if __name__ == "__main__":
    main()
