#!/usr/bin/env python3
"""Draw the Cutest Puppy -- a tiny cream-golden puppy peeking out of a
warm woven basket, drawn procedurally pixel by pixel with only the
Python standard library.

The picture is painted on a canvas twice the final size, then every
2x2 block of pixels is averaged down to one pixel, which softens all
edges. The program is fully deterministic: same bytes on every run,
no clock, no randomness, no network, no files read. It writes exactly
one file: entry.png inside the output directory given as argv[1]
(default: "output").
"""

import binascii
import math
import os
import struct
import sys
import zlib

S = 2  # supersampling factor
FW, FH = 900, 900  # final size
W, H = FW * S, FH * S
STRIDE = W * 3

# ---------------- palette ----------------
TOP = (253, 228, 208)       # pale peach, top of background
BOTTOM = (251, 239, 216)    # warm cream, bottom of background
FUR = (246, 220, 174)       # cream-golden face fur
FUR_DARK = (232, 200, 150)  # soft rim under the head
FUR_LIGHT = (250, 234, 200) # pale chest fur
EAR = (216, 163, 90)        # honey-gold floppy ears
EAR_INNER = (196, 142, 64)
BOW = (203, 140, 150)       # dusty-rose bow
BOW_DARK = (188, 122, 134)
EYE_OUTER = (74, 46, 26)
IRIS = (96, 60, 34)
PUPIL = (22, 12, 6)
NOSE = (188, 120, 108)      # pinkish-brown nose
MOUTH = (150, 88, 76)
TONGUE = (243, 164, 171)
PAW = (248, 228, 192)
PAW_SHADE = (236, 208, 168)
PAD = (243, 186, 183)       # pale pink toe pads
BASKET_LIGHT = (201, 156, 107)
BASKET_DARK = (179, 133, 84)
BAND_SEP = (146, 108, 66)
RIM = (139, 102, 62)
RIM_LIGHT = (168, 128, 84)

HEAD_CX, HEAD_CY = 450.0, 375.0
HEAD_RX, HEAD_RY = 245.0, 225.0
TILT = math.radians(-5.0)

BLOBS = [  # soft out-of-focus light circles in the background
    (140, 150, 185, (250, 216, 222)),
    (795, 115, 150, (250, 221, 225)),
    (825, 765, 195, (219, 232, 209)),
    (85, 775, 160, (223, 233, 211)),
    (450, 85, 120, (250, 222, 226)),
]
PETALS = [  # tiny faded petals drifting near the edges (x, y, angle deg)
    (95, 295, 30), (825, 300, -20), (110, 640, 15),
    (790, 650, -35), (700, 105, 40),
]

# ---------------- tiny raster helpers ----------------
# All coordinates are in final 900x900 space and are scaled by S here.


def _span(px, y2, x0, x1, cb):
    if y2 < 0 or y2 >= H:
        return
    if x0 < 0:
        x0 = 0
    if x1 > W:
        x1 = W
    if x1 <= x0:
        return
    base = y2 * STRIDE
    px[base + x0 * 3: base + x1 * 3] = cb * (x1 - x0)


def fill_rect(px, x0, y0, x1, y1, color):
    cb = bytes(color)
    xa, xb = int(x0 * S), int(x1 * S)
    for y2 in range(max(0, int(y0 * S)), min(H, int(y1 * S))):
        _span(px, y2, xa, xb, cb)


def fill_ellipse(px, cx, cy, rx, ry, color, rot=0.0):
    cb = bytes(color)
    cr, sr = math.cos(rot), math.sin(rot)
    hh = math.sqrt((rx * sr) ** 2 + (ry * cr) ** 2)
    y0 = int((cy - hh) * S)
    y1 = int((cy + hh) * S)
    a = (cr * cr) / (rx * rx) + (sr * sr) / (ry * ry)
    bcoef = 2.0 * (cr * sr / (rx * rx) - sr * cr / (ry * ry))
    ccoef = (sr * sr) / (rx * rx) + (cr * cr) / (ry * ry)
    for y2 in range(max(0, y0), min(H, y1 + 1)):
        y = y2 / S
        dy = y - cy
        b = bcoef * dy
        c = ccoef * dy * dy - 1.0
        disc = b * b - 4.0 * a * c
        if disc < 0.0:
            continue
        sq = math.sqrt(disc)
        u1 = (-b - sq) / (2.0 * a)
        u2 = (-b + sq) / (2.0 * a)
        _span(px, y2, int((cx + u1) * S), int((cx + u2) * S) + 1, cb)


def fill_circle(px, cx, cy, r, color):
    fill_ellipse(px, cx, cy, r, r, color)


def fill_triangle(px, p1, p2, p3, color):
    cb = bytes(color)
    pts = sorted((p1, p2, p3), key=lambda p: p[1])
    (x1, y1), (x2, y2), (x3, y3) = pts
    if y3 == y1:
        return
    for y in range(int(y1), int(y3) + 1):
        if y < y2:
            t = 0.0 if y2 == y1 else (y - y1) / (y2 - y1)
            xa = x1 + (x2 - x1) * t
        else:
            t = 0.0 if y3 == y2 else (y - y2) / (y3 - y2)
            xa = x2 + (x3 - x2) * t
        t = (y - y1) / (y3 - y1)
        xb = x1 + (x3 - x1) * t
        if xa > xb:
            xa, xb = xb, xa
        for yy in range(int(y * S), int(y * S) + S):
            _span(px, yy, int(xa * S), int(xb * S) + 1, cb)


def bezier_dots(px, p0, p1, p2, color, dot_r, n=26):
    for i in range(n + 1):
        t = i / n
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        fill_circle(px, x, y, dot_r, color)


def mix(c1, c2, t):
    return tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def grad_color(y):
    t = y / FH
    if t < 0.0:
        t = 0.0
    elif t > 1.0:
        t = 1.0
    return mix(TOP, BOTTOM, t)


def face_point(ox, oy):
    """A point in head-local coordinates, rotated with the head tilt."""
    c, s = math.cos(TILT), math.sin(TILT)
    return (HEAD_CX + ox * c - oy * s, HEAD_CY + ox * s + oy * c)


# ---------------- scene ----------------

def draw_background(px):
    for y2 in range(H):
        c = bytes(grad_color(y2 / S))
        px[y2 * STRIDE:(y2 + 1) * STRIDE] = c * W
    for (bx, by, br, col) in BLOBS:
        base = grad_color(by)
        rings = 9
        for k in range(rings):
            frac = 1.0 - k / rings
            alpha = 0.05 + 0.42 * (1.0 - frac)
            fill_ellipse(px, bx, by, br * frac, br * frac * 0.92,
                         mix(base, col, alpha))
    for (pxx, pyy, ang) in PETALS:
        fill_ellipse(px, pxx, pyy, 11, 6, (247, 208, 214),
                     rot=math.radians(ang))


def draw_ears(px):
    # left ear (viewer left), long and floppy, honey gold, sticking
    # out well clear of the head so it reads as an ear, not a halo
    fill_ellipse(px, 195, 470, 95, 200, EAR, rot=math.radians(26))
    fill_ellipse(px, 205, 480, 55, 150, (188, 132, 58),
                 rot=math.radians(26))
    # right ear
    fill_ellipse(px, 705, 465, 95, 195, EAR, rot=math.radians(-24))
    fill_ellipse(px, 695, 475, 55, 148, (188, 132, 58),
                 rot=math.radians(-24))


def draw_eye(px, ex, ey):
    fill_circle(px, ex, ey, 55, EYE_OUTER)
    fill_circle(px, ex, ey, 45, IRIS)
    fill_circle(px, ex, ey, 30, PUPIL)
    # two sparkles so the eyes look wet, alive and pleading
    fill_circle(px, ex - 17, ey - 18, 15, (255, 255, 255))
    fill_circle(px, ex + 15, ey + 15, 7, (255, 255, 255))


def draw_basket(px):
    # soft ground shadow under the basket
    fill_ellipse(px, 450, 886, 320, 16, (232, 205, 175))
    y0, y1 = 552, 878
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        hw = 332.0 - 32.0 * t
        if y > 850:
            d = y - 850
            hw -= 28.0 - math.sqrt(max(0.0, 28.0 * 28.0 - d * d))
        x0 = int(450.0 - hw)
        x1 = int(450.0 + hw)
        if y < 580:
            continue  # rim band is drawn separately below
        band = (y - 580) // 44
        if (y - 580) % 44 < 3:
            col = BAND_SEP
        elif band % 2 == 0:
            col = BASKET_LIGHT
        else:
            col = BASKET_DARK
        fill_rect(px, x0, y, x1, y + 1, col)
        # vertical weave: short darker strips, offset on alternating bands
        off = 23 if band % 2 else 0
        strip = (186, 140, 92) if band % 2 == 0 else (164, 118, 72)
        sx = x0 + off
        while sx < x1:
            fill_rect(px, sx, y, min(sx + 8, x1), y + 1, strip)
            sx += 46
    # thick rounded rim, a little darker than the body
    for y in range(552, 581):
        if y < 564:
            d = 12 - (y - 552)
            shrink = 12.0 - math.sqrt(max(0.0, 144.0 - d * d))
        elif y > 568:
            d = y - 568
            shrink = 12.0 - math.sqrt(max(0.0, 144.0 - d * d))
        else:
            shrink = 0.0
        hw = 340.0 - shrink
        col = RIM_LIGHT if y < 557 else RIM
        fill_rect(px, 450.0 - hw, y, 450.0 + hw, y + 1, col)


def draw_paw(px, cx):
    fill_ellipse(px, cx, 610, 84, 58, (232, 202, 158))
    fill_ellipse(px, cx, 606, 78, 52, PAW)
    fill_ellipse(px, cx, 632, 60, 22, PAW_SHADE)
    # three little toe pads at the top of the paw, facing the viewer
    for dx, py in ((-32, 580), (0, 574), (32, 580)):
        fill_ellipse(px, cx + dx, py, 13, 17, PAD)


def draw_bow(px):
    # small dusty-rose bow pinned on the visible part of the left ear
    fill_ellipse(px, 152, 335, 20, 11, BOW, rot=math.radians(-28))
    fill_ellipse(px, 188, 335, 20, 11, BOW, rot=math.radians(28))
    fill_ellipse(px, 160, 356, 6, 13, BOW, rot=math.radians(-15))
    fill_ellipse(px, 180, 356, 6, 13, BOW, rot=math.radians(15))
    fill_circle(px, 170, 335, 9, BOW_DARK)


def draw_scene(px):
    draw_background(px)
    # soft shadow inside the basket, behind the puppy's head
    fill_ellipse(px, 450, 570, 340, 70, (122, 86, 54))
    draw_ears(px)
    # head: a slightly larger darker ellipse first gives a soft rim
    fill_ellipse(px, HEAD_CX, HEAD_CY + 7, HEAD_RX + 5, HEAD_RY + 5,
                 FUR_DARK, rot=TILT)
    fill_ellipse(px, HEAD_CX, HEAD_CY, HEAD_RX, HEAD_RY, FUR, rot=TILT)
    # little tuft of hair on top
    fill_circle(px, 428, 150, 13, (240, 210, 160))
    fill_circle(px, 450, 141, 15, (240, 210, 160))
    fill_circle(px, 472, 150, 13, (240, 210, 160))
    # warm light from upper left, soft shade on the right
    fill_ellipse(px, 335, 268, 105, 78, mix(FUR, (255, 244, 220), 0.45),
                 rot=-0.35)
    fill_ellipse(px, 605, 440, 85, 105, (238, 206, 152), rot=0.2)
    # pale chest fur showing between the paws (drawn before the face
    # so the muzzle, mouth and tongue paint over its top edge)
    fill_ellipse(px, 450, 540, 100, 48, FUR_LIGHT)
    # lighter muzzle patch around nose and mouth
    mx, my = face_point(0, 88)
    fill_ellipse(px, mx, my, 105, 72, (250, 232, 196), rot=TILT)
    # faint blush on both cheeks
    blush = mix(FUR, (246, 190, 190), 0.45)
    for ox in (-138, 138):
        bx, by = face_point(ox, 102)
        fill_ellipse(px, bx, by, 38, 20, blush, rot=TILT)
    # big round eyes, set high and close together for a baby look
    for ox in (-80, 80):
        ex, ey = face_point(ox, -50)
        draw_eye(px, ex, ey)
    # small raised eyebrows, a soft surprised look
    for ox, tilt_extra in ((-80, -0.20), (80, 0.15)):
        bx, by = face_point(ox, -108)
        fill_ellipse(px, bx, by, 30, 6.5, (200, 160, 105),
                     rot=TILT + tilt_extra)
    # small rounded-triangle nose, pinkish brown, with a shine
    n1 = face_point(-34, 70)
    n2 = face_point(34, 70)
    n3 = face_point(0, 112)
    fill_triangle(px, n1, n2, n3, NOSE)
    hx, hy = face_point(-13, 78)
    fill_ellipse(px, hx, hy, 9, 5, (255, 255, 255), rot=TILT)
    # tiny pink tongue peeking out, then the shy little smile
    tx, ty = face_point(0, 142)
    fill_ellipse(px, tx, ty, 21, 13, TONGUE, rot=TILT)
    bezier_dots(px, face_point(0, 104), face_point(0, 120),
                face_point(0, 120), MOUTH, 4.0, n=6)
    bezier_dots(px, face_point(0, 120), face_point(-16, 140),
                face_point(-34, 126), MOUTH, 4.5)
    bezier_dots(px, face_point(0, 120), face_point(16, 140),
                face_point(34, 126), MOUTH, 4.5)
    draw_basket(px)
    draw_paw(px, 330)
    draw_paw(px, 570)
    draw_bow(px)


# ---------------- output ----------------

def downsample(px):
    """Average each 2x2 block into one pixel, with a whisper of vignette
    so the eye is drawn to the middle of the picture."""
    out = bytearray(FW * FH * 3)
    half = (FH - 1) / 2.0
    rowf = [256 - int(11 * ((y - half) / half) ** 2) for y in range(FH)]
    colf = [256 - int(11 * ((x - half) / half) ** 2) for x in range(FW)]
    for oy in range(FH):
        rf = rowf[oy]
        base0 = (oy * 2) * STRIDE
        base1 = base0 + STRIDE
        orow = oy * FW * 3
        for ox in range(FW):
            x2 = ox * 2 * 3
            f = rf * colf[ox] // 256
            o = orow + ox * 3
            out[o] = ((px[base0 + x2] + px[base0 + x2 + 3]
                       + px[base1 + x2] + px[base1 + x2 + 3] + 2) // 4
                      * f // 256)
            out[o + 1] = ((px[base0 + x2 + 1] + px[base0 + x2 + 4]
                           + px[base1 + x2 + 1] + px[base1 + x2 + 4] + 2)
                          // 4 * f // 256)
            out[o + 2] = ((px[base0 + x2 + 2] + px[base0 + x2 + 5]
                           + px[base1 + x2 + 2] + px[base1 + x2 + 5] + 2)
                          // 4 * f // 256)
    return out


def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data
            + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF))


def write_png(path, rgb):
    raw = bytearray()
    for y in range(FH):
        raw.append(0)
        raw += rgb[y * FW * 3:(y + 1) * FW * 3]
    comp = zlib.compress(bytes(raw), 6)
    ihdr = struct.pack(">IIBBBBB", FW, FH, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(data)


def build_canvas():
    px = bytearray(W * H * 3)
    draw_scene(px)
    return px


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "output"
    os.makedirs(outdir, exist_ok=True)
    rgb = downsample(build_canvas())
    write_png(os.path.join(outdir, "entry.png"), rgb)


if __name__ == "__main__":
    main()
