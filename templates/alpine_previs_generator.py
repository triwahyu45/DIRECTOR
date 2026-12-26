"""Standalone procedural 3D alpine previs generator (Python + NumPy + Pillow + FFmpeg).

Generates an original 16:9 golden-hour alpine valley flythrough with a twin-tail jet,
per-pixel z-buffered craft mesh, continuous winding river sheen, subtle camera viewfinder,
MP4 output (`director.mp4`, 24 fps, H.264 yuv420p, +faststart), and hero WebP (`director.webp`).

Usage:
    python -B alpine_previs_generator.py           # render full 5s MP4 + hero WebP
    python -B alpine_previs_generator.py --stills  # render 5 look-proof stills only
"""
from math import cos, pi, sin
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 406
OUT = Path(__file__).resolve().parent
R = random.Random(1203)
N = 120


def load_font(size: int = 10):
    candidates = [
        Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/consola.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        Path("/System/Library/Fonts/Menlo.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


FONT = load_font(10)


def rgb(hex_str: str):
    return tuple(bytes.fromhex(hex_str))


def mix(a, b, t: float):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def terrain():
    faces = []
    caps = {}

    def tri(a, b, c, tint):
        faces.append((a, b, c, tint))
        return len(faces) - 1

    def quad(a, b, c, d, tint):
        tri(a, b, c, tint)
        tri(a, c, d, tint)

    for side in (-1, 1):
        for layer in range(3):
            nodes = []
            for i in range(27):
                z = 15 + i * 21 + R.uniform(-7, 7)
                edge = 39 + layer * 40 + 5 * sin(z * 0.036 + side)
                summit = R.uniform(23, 39) + layer * 20 + 9 * sin(i * 0.89 + side + layer)
                if layer == 0 and i in (4, 6, 9):
                    summit += 9
                nodes.append(
                    (
                        (side * (edge + R.uniform(-2, 6)), -11, z - 4),
                        (side * (edge + 10 + R.uniform(-3, 6)), summit * 0.34, z - 8),
                        (side * (edge + 20 + R.uniform(-8, 15)), summit, z),
                        (side * (edge + 51 + R.uniform(-5, 12)), summit * 0.24, z + 5),
                    )
                )
            for i, (row, nxt) in enumerate(zip(nodes, nodes[1:])):
                a, m, p, d = row
                b, k, q, e = nxt
                dark = rgb(["204469", "305a83", "467695"][layer])
                light = rgb(["658b9a", "80a6b3", "a6bdc4"][layer])
                v = (i * 7 % 13) / 12
                tri(a, b, m, mix(dark, light, 0.10 + v * 0.24))
                tri(m, b, k, mix(dark, light, 0.30 + v * 0.24))
                cap1 = tri(m, k, p, mix(dark, light, 0.44 + v * 0.45))
                tri(p, k, q, mix(dark, light, 0.05 + v * 0.50))
                tri(p, q, e, mix(dark, light, 0.10 + v * 0.38))
                tri(p, e, d, mix(dark, light, 0.14 + v * 0.27))
                interp = lambda x, y, t: tuple(u + (w - u) * t for u, w in zip(x, y))
                il = interp(p, m, 0.27 + v * 0.13)
                ir = interp(p, k, 0.28 + v * 0.12)
                mid = interp(il, ir, 0.54)
                tongue = interp(mid, interp(m, k, 0.54), 0.34 if i % 3 else 0.53)
                snow = rgb("fff0c5")
                caps[cap1] = [
                    (np.array((p, il, tongue)), snow),
                    (np.array((p, tongue, ir)), mix(snow, rgb("fdf6e2"), 0.29)),
                ]
            if layer == 0:
                for i in range(158):
                    pair = i % 25
                    a, m, *_ = nodes[pair]
                    b, k, *_ = nodes[pair + 1]
                    u = R.random()
                    v = R.uniform(0.26, 0.88)
                    x, y, z = [(a[j] * (1 - u) + b[j] * u) * (1 - v) + (m[j] * (1 - u) + k[j] * u) * v for j in range(3)]
                    x -= side * 0.48
                    y += 0.3
                    h = R.uniform(2.3, 5.2)
                    w = h * 0.29
                    tint = rgb(R.choice(("102f47", "153951", "21485a", "1c4860")))
                    for sy, sw in [(0, w), (0.26 * h, w * 0.75)]:
                        tri((x - w + sw - w * 0.06, y + sy, z), (x + w - sw + w * 0.64, y + sy, z), (x, y + h + sy, z), tint)
    floor_start = len(faces)
    keys = []
    for i in range(31):
        z = 6 + i * 20
        keys.extend((0, 0))
        quad((-100, -13, z), (100, -13, z), (100, -13, z + 20), (-100, -13, z + 20), rgb(("2c526a", "2f556d", "30576e")[i % 3]))
    verts = np.array([f[:3] for f in faces])
    colors = [f[3] for f in faces]
    return verts, colors, caps, np.array([3] * floor_start + keys)


def craft():
    faces = []
    crimson, bright, wine = rgb("df243a"), rgb("ff5345"), rgb("7c1730")
    ivory, navy, steel = rgb("fff1d2"), rgb("18304a"), rgb("475870")

    def shape(points, color):
        faces.append((np.array(points), color))

    stations = [(-4.25, 0.14, 0.12), (-3.16, 0.58, 0.42), (-1.38, 0.86, 0.65), (0.34, 0.88, 0.61), (2.25, 0.64, 0.47), (3.55, 0.06, 0.06)]
    for (z, x, y), (zz, xx, yy) in zip(stations, stations[1:]):
        for i in range(8):
            a, b = 2 * pi * i / 8, 2 * pi * (i + 1) / 8
            shade = (sin((a + b) / 2) + 1) * 0.5
            color = mix(wine, bright, shade) if i not in (3, 7) else ivory
            shape([(x * cos(a), y * sin(a), z), (x * cos(b), y * sin(b), z), (xx * cos(b), yy * sin(b), zz), (xx * cos(a), yy * sin(a), zz)], color)

    for s in (-1, 1):
        def surface(points, c):
            shape([(s * x, y, z) for x, y, z in points], c)

        root, end = np.array((0.57, 0.062, 1.22)), np.array((0.77, 0.072, -2.57))
        tip, tip2 = np.array((4.55, -0.15, -1.69)), np.array((4.55, -0.15, -2.15))

        def wing(t, u):
            return (root * (1 - u) + end * u) * (1 - t) + (tip * (1 - u) + tip2 * u) * t

        for t, u, c in [(0, 0.76, crimson if s > 0 else bright), (0.76, 0.87, ivory), (0.87, 1, wine if s > 0 else crimson)]:
            surface([wing(t, 0), wing(u, 0), wing(u, 1), wing(t, 1)], c)
        surface([(0.57, 0.074, 1.234), (4.55, -0.15, -1.69), (4.55, -0.205, -1.69), (0.57, 0.013, 1.234)], ivory)
        surface([(0.47, 0.15, 2.29), (1.72, 0.22, 1.40), (1.72, 0.22, 1.19), (0.57, 0.15, 1.34)], ivory)

        def tail(t, u):
            r0 = np.array((0.58, 0.03, -2.15)) * (1 - u) + np.array((0.61, 0.04, -4.14)) * u
            t0 = np.array((1.36, 1.48, -3.25)) * (1 - u) + np.array((1.40, 1.48, -4.12)) * u
            return r0 * (1 - t) + t0 * t

        for a, b, c in [(0, 0.81, bright if s < 0 else crimson), (0.81, 1, ivory)]:
            surface([tail(a, 0), tail(b, 0), tail(b, 1), tail(a, 1)], c)
        surface([(0.31 + 0.124 * cos(i * pi / 4), -0.04 + 0.124 * sin(i * pi / 4), -3.93) for i in range(8)], steel)
        surface([(0.31 + 0.081 * cos(i * pi / 4), -0.04 + 0.081 * sin(i * pi / 4), -3.949) for i in range(8)], rgb("f7a166"))

    canopy = [(-0.55, 0.57, 0.27), (-0.12, 0.89, 0.30), (0.95, 0.91, 0.305), (1.82, 0.51, 0.18)]
    for (z, y, r), (zz, yy, rr) in zip(canopy, canopy[1:]):
        shape([(-r, 0.50, z), (0, y, z), (0, yy, zz), (-rr, 0.54, zz)], rgb("367987"))
        shape([(0, y, z), (r, 0.50, z), (rr, 0.54, zz), (0, yy, zz)], navy)
    return faces


def flight(t: float):
    return np.array([8.5 * sin(0.94 * t - 0.61), 6.9 + 1.74 * sin(0.84 * t - 0.18), 31.0 + 18.5 * t])


def basis(pos, target, roll: float):
    forward = target - pos
    forward = forward / np.linalg.norm(forward)
    right = np.cross([0, 1, 0], forward)
    right /= np.linalg.norm(right)
    up = np.cross(forward, right)
    return np.array([right * cos(roll) + up * sin(roll), up * cos(roll) - right * sin(roll), forward]).T


def project(points, camera, axes):
    v = (points - camera) @ axes
    z = v[..., 2]
    d = 1 / np.maximum(z, 1.7)
    return np.stack((W * 0.5 + 667 * v[..., 0] * d, H * 0.5 - 667 * v[..., 1] * d), axis=-1), z


TERRAIN, TINTS, CAPS, ORDER = terrain()
CRAFT = craft()
FOG = rgb("95aeba")
YY, XX = np.ogrid[:H, :W]
CLOUDS = [(-0.23, 0.35, 155, 10), (0.19, 0.18, 120, 12), (0.55, 0.285, 96, 9), (0.8, 0.12, 130, 7), (1.19, 0.275, 190, 12)]


def paint_sky(t: float, roll: float):
    y = YY + (XX - W * 0.5) * roll * 0.57
    r = np.clip(y / (H * 0.73), 0, 1)[..., None]
    sky = np.array((26, 119, 165)) + (np.array((255, 159, 111)) - np.array((26, 119, 165))) * r
    sx, sy = W * (0.685 - 0.034 * t), H * (0.195 + roll * 0.19)
    glow = np.exp(-(((XX - sx) / 133) ** 2 + ((YY - sy) / 105) ** 2))[..., None] * 0.76
    sky = sky * (1 - glow) + np.array((255, 187, 121)) * glow
    base = Image.fromarray(np.uint8(sky))
    d = ImageDraw.Draw(base)
    d.ellipse((sx - 37, sy - 37, sx + 37, sy + 37), fill=rgb("fff0bc"))
    for x, cy, w, h in CLOUDS:
        ax = x * W + 36 - 6 * t
        ay = cy * H + (ax - W * 0.5) * roll * 0.42
        d.polygon([(ax, ay + h * 0.44), (ax + w * 0.23, ay + h * 0.12), (ax + w * 0.44, ay - h * 0.35), (ax + w * 0.66, ay - h * 0.29), (ax + w * 0.79, ay), (ax + w, ay + h * 0.53), (ax + w * 0.41, ay + h * 0.72)], fill=rgb("f1b29e"))
        d.polygon([(ax + w * 0.11, ay + h * 0.39), (ax + w * 0.44, ay - h * 0.35), (ax + w * 0.66, ay - h * 0.29), (ax + w, ay + h * 0.53), (ax + w * 0.55, ay + h * 0.24)], fill=rgb("fcd0ad"))
    return base


def render_frame(i: int):
    t = i / 24
    p = flight(t)
    camera = p + np.array([11.0 - 2.9 * t, 6.0 + 0.57 * sin(t * 0.71), -25.5 + 0.65 * t])
    target = p + np.array([1.6 * sin(t * 0.85), 0.15, 13.0])
    roll = 0.061 * sin(t * 1.39 + 0.45)
    mat = basis(camera, target, roll)
    out = paint_sky(t, roll)
    d = ImageDraw.Draw(out)

    xy, z = project(TERRAIN, camera, mat)
    visible = (z.min(axis=1) > 1.7) & (xy[:, :, 0].max(axis=1) > 0) & (xy[:, :, 0].min(axis=1) < W) & (xy[:, :, 1].max(axis=1) > 0) & (xy[:, :, 1].min(axis=1) < H)
    depths = z.mean(axis=1)
    sorted_ids = np.flatnonzero(visible)[np.lexsort((-depths[visible], ORDER[visible]))]

    for j in sorted_ids[ORDER[sorted_ids] == 0]:
        fog = min(0.89, (depths[j] / 415) ** 1.33)
        d.polygon([tuple(v) for v in xy[j]], fill=mix(TINTS[j], FOG, fog))

    depths_water = np.linspace(max(7, camera[2] + 8), 600, 175)
    mid = 5.8 * np.sin(depths_water * 0.032) + 1.4 * np.sin(depths_water * 0.071 + 1)

    def bank(fraction: float):
        x = mid + fraction * (4.1 + 0.78 * np.sin(depths_water * 0.025))
        xyz = np.stack((x, np.full_like(x, -12.45), depths_water), axis=-1)
        return [tuple(v) for v in project(xyz, camera, mat)[0]]

    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).polygon(bank(-1) + bank(1)[::-1], fill=255)
    horizon = H * 0.28
    sheen = Image.new("RGB", (1, H))
    sheen.putdata([mix(rgb("7ea7ac"), rgb("3e8a94"), max(0, min(1, (y - horizon) / (H - horizon)))) for y in range(H)])
    out.paste(sheen.resize((W, H)), (0, 0), mask)
    d = ImageDraw.Draw(out)
    d.polygon(bank(-0.24) + bank(0.22)[::-1], fill=rgb("76a6aa"))

    for j in sorted_ids[ORDER[sorted_ids] != 0]:
        fog = min(0.89, (depths[j] / 415) ** 1.33)
        d.polygon([tuple(v) for v in xy[j]], fill=mix(TINTS[j], FOG, fog))
        for cap, tint in CAPS.get(j, ()):
            uv, _ = project(cap, camera, mat)
            d.polygon([tuple(v) for v in uv], fill=mix(tint, FOG, fog))

    tangent = flight(t + 0.06) - flight(t - 0.06)
    aircraft = basis(p, p + tangent, -0.69 * sin(1.40 * t + 0.38) - 0.10)

    trail = Image.new("RGBA", (W, H))
    g = ImageDraw.Draw(trail)
    for s in (-1, 1):
        track = []
        for q in range(26):
            pt = t - q * 0.047
            pos = flight(pt)
            b = basis(pos, pos + flight(pt + 0.06) - flight(pt - 0.06), -0.69 * sin(1.40 * pt + 0.38) - 0.10)
            track.append(pos + np.array([4.55 * s, -0.15, -2.15]) @ b.T)
        uv, tz = project(np.array(track), camera, mat)
        for k in range(len(uv) - 1, 0, -1):
            if tz[k] > 1.7 and tz[k - 1] > 1.7:
                g.line((tuple(uv[k]), tuple(uv[k - 1])), fill=(227, 243, 239, round(110 * (1 - k / 27))), width=2 if k < 13 else 1)
    out.paste(trail, (0, 0), trail)

    depth_buffer = np.full((H, W), np.inf)
    picture = np.asarray(out).copy()
    for face, tint in CRAFT:
        uv, depth = project(p + face @ aircraft.T, camera, mat)
        for j in range(1, len(face) - 1):
            idx = [0, j, j + 1]
            tri, iz = uv[idx], 1 / depth[idx]
            x0, x1 = max(0, int(np.floor(tri[:, 0].min()))), min(W, int(np.ceil(tri[:, 0].max())) + 1)
            y0, y1 = max(0, int(np.floor(tri[:, 1].min()))), min(H, int(np.ceil(tri[:, 1].max())) + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            a, b, c = tri
            Y, X = np.ogrid[y0:y1, x0:x1]
            denom = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(denom) < 1e-8:
                continue
            ba = ((b[1] - c[1]) * (X + 0.5 - c[0]) + (c[0] - b[0]) * (Y + 0.5 - c[1])) / denom
            bb = ((c[1] - a[1]) * (X + 0.5 - c[0]) + (a[0] - c[0]) * (Y + 0.5 - c[1])) / denom
            bc = 1 - ba - bb
            ztest = 1 / (ba * iz[0] + bb * iz[1] + bc * iz[2])
            target_buf = depth_buffer[y0:y1, x0:x1]
            take = (ba >= 0) & (bb >= 0) & (bc >= 0) & (ztest < target_buf)
            target_buf[take] = ztest[take]
            picture[y0:y1, x0:x1][take] = tint

    out = Image.fromarray(picture)
    layer = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(layer)
    accents = (241, 243, 226, 222)
    for x, y, sx, sy in ((60, 54, 1, 1), (W - 61, 54, -1, 1), (60, H - 55, 1, -1), (W - 61, H - 55, -1, -1)):
        d.line((x, y, x + 15 * sx, y), fill=accents)
        d.line((x, y, x, y + 11 * sy), fill=accents)
    for x in (W // 3, 2 * W // 3):
        d.line((x, 54, x, 59), fill=accents)
        d.line((x, H - 60, x, H - 55), fill=accents)
    d.rounded_rectangle((68, 62, 230, 81), radius=6, fill=(13, 28, 46, 190))
    d.text((76, 65), "CAM 01  ·  35MM  ·  24FPS", font=FONT, fill=accents)
    out.paste(layer, (0, 0), layer)
    return out


if __name__ == "__main__":
    if "--stills" in sys.argv:
        for idx in (0, 28, 64, 92, 119):
            render_frame(idx).save(OUT / f"look_{idx:03}.png")
        raise SystemExit(0)

    begun = time.monotonic()
    ffmpeg = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostats", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(OUT / "director.mp4"),
    ]
    hero = render_frame(88)
    hero.save(OUT / "director.webp", format="WEBP", quality=93, method=6)
    with subprocess.Popen(ffmpeg, stdin=subprocess.PIPE) as proc:
        for idx in range(N):
            proc.stdin.write(render_frame(idx).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    print(f"Rendered {N} original frames in {time.monotonic() - begun:.1f}s", flush=True)
