import math
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from config import Config

RATING_THRESHOLDS = (0, 1000, 2000, 4000, 7000, 10000, 12000, 13000, 14000, 14500, 15000, 16000)
SLOT_CENTERS_X = (337.5, 389.5, 441.5, 494.5, 546.5)


def get_rating_tier(rating: int, style: str) -> int:
    if not isinstance(rating, int) or isinstance(rating, bool) or not (0 <= rating <= 99999):
        raise ValueError(f'DX rating must be an integer between 0 and 99999, got {rating!r}')

    tier = bisect_right(RATING_THRESHOLDS, rating)
    return min(tier, 11) if style == 'prism' else tier


def get_frame_path(rating: int, style: str) -> Path:
    filename = f'{get_rating_tier(rating, style):02d}.png'
    assets_dir = Path(Config.ASSETS_DIR) / 'dx_rating'
    for folder in (style, 'circle'):
        path = assets_dir / folder / filename
        if path.is_file():
            return path
    raise FileNotFoundError(f'Rating frame asset not found: {assets_dir / style / filename}')


def _load_font(size: int, font_path: str | Path) -> ImageFont.FreeTypeFont:
    path = Path(font_path)
    if not path.is_file():
        raise FileNotFoundError(f'Digit font not found: {path}')
    return ImageFont.truetype(str(path), size)


def _lerp_rgb(c1: tuple[float, float, float], c2: tuple[float, float, float], t: float):
    t = max(0.0, min(1.0, t))
    return (
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
    )


def _draw_digits(canvas: Image.Image, rating: int, font_path: str | Path) -> None:
    scale = 2
    box_x, box_w, box_h = 300, 284, canvas.height
    cy = (66.5 + (canvas.height - 128) // 2) * scale

    ref_h = _load_font(100, font_path).getbbox('0')
    font_size = round(100 * (56 * scale) / max(1, ref_h[3] - ref_h[1]))
    stroke_w = round(1.8 * scale)
    font = _load_font(font_size, font_path)

    _, ref_top, _, ref_bot = font.getbbox('0', stroke_width=stroke_w)
    ref_cy = (ref_top + ref_bot) / 2.0
    ink_h = max(1, ref_bot - ref_top)

    hi_size = (box_w * scale, box_h * scale)
    stroke_layer = Image.new('RGBA', hi_size, (0, 0, 0, 0))
    fill_mask = Image.new('L', hi_size, 0)
    stroke_draw = ImageDraw.Draw(stroke_layer)
    mask_draw = ImageDraw.Draw(fill_mask)

    digits = str(rating)
    start_slot = len(SLOT_CENTERS_X) - len(digits)
    for i, ch in enumerate(digits):
        bbox = font.getbbox(ch, stroke_width=stroke_w)
        x = (SLOT_CENTERS_X[start_slot + i] - box_x) * scale - (bbox[0] + bbox[2]) / 2.0
        y = cy - ref_cy
        stroke_draw.text(
            (x, y),
            ch,
            font=font,
            fill=(48, 32, 4, 255),
            stroke_width=stroke_w,
            stroke_fill=(48, 32, 4, 255),
        )
        mask_draw.text((x, y), ch, font=font, fill=255)

    grad = Image.new('RGBA', hi_size, (0, 0, 0, 0))
    grad_draw = ImageDraw.Draw(grad)
    y0 = round(cy - ink_h / 2.0)
    for dy in range(ink_h + 1):
        r, g, b = _lerp_rgb((255, 224, 34), (224, 170, 6), dy / ink_h)
        grad_draw.line(
            [(0, y0 + dy), (hi_size[0], y0 + dy)], fill=(round(r), round(g), round(b), 255)
        )

    fill_layer = Image.new('RGBA', hi_size, (0, 0, 0, 0))
    fill_layer.paste(grad, (0, 0), fill_mask)

    overlay = Image.alpha_composite(stroke_layer, fill_layer).resize(
        (box_w, box_h), Image.Resampling.LANCZOS
    )
    canvas.alpha_composite(overlay, (box_x, 0))


def _sdf_triangle(px: float, py: float, verts: tuple[tuple[float, float], ...]) -> float:
    dist = math.inf
    pos = neg = True
    for i in range(3):
        ax, ay = verts[i]
        bx, by = verts[(i + 1) % 3]
        abx, aby = bx - ax, by - ay
        apx, apy = px - ax, py - ay
        t = max(0.0, min(1.0, (apx * abx + apy * aby) / (abx * abx + aby * aby)))
        dist = min(dist, math.hypot(apx - abx * t, apy - aby * t))
        cross = abx * apy - aby * apx
        pos &= cross >= 0.0
        neg &= cross <= 0.0
    return -dist if (pos or neg) else dist


def _sdf_box(px: float, py: float, cx: float, cy: float, half_w: float, half_h: float) -> float:
    qx, qy = abs(px - cx) - half_w, abs(py - cy) - half_h
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)


def _blend(
    dst: tuple[float, float, float, float], src: tuple[float, float, float, float]
) -> tuple[float, float, float, float]:
    sa, da = src[3], dst[3]
    out_a = sa + da * (1.0 - sa)
    if out_a <= 1e-6:
        return (0.0, 0.0, 0.0, 0.0)
    k = da * (1.0 - sa)
    inv_a = 1.0 / out_a
    return (
        (src[0] * sa + dst[0] * k) * inv_a,
        (src[1] * sa + dst[1] * k) * inv_a,
        (src[2] * sa + dst[2] * k) * inv_a,
        out_a,
    )


@lru_cache(maxsize=1)
def _render_up_arrow() -> Image.Image:
    width, height = 88, 96
    cx, cy = width / 2.0, height / 2.0
    r_inner, aa = 2.0, 0.85
    t_fill, t_brown, t_cream, t_rim = r_inner, r_inner + 5.4, r_inner + 8.6, r_inner + 9.7

    tri = ((cx, cy - 28.5), (cx + 24.5, cy + 3.0), (cx - 24.5, cy + 3.0))
    shaft_half_w, shaft_cy, shaft_half_h = 10.5, cy + 12.25, 16.25

    # Diagonal yellow/orange split line across inner fill
    pa_x, pa_y = cx - (shaft_half_w + r_inner) * 0.90, cy + (28.5 + r_inner) * 0.92
    ldx = (cx + (24.5 + r_inner) * 0.85) - pa_x
    ldy = (cy + (3.0 + r_inner) - 9.0) - pa_y
    l_len = math.hypot(ldx, ldy)
    diag_nx, diag_ny = -ldy / l_len, ldx / l_len

    y_min, y_span = cy - 30.5, 61.0

    def cov(d: float, t: float) -> float:
        return max(0.0, min(1.0, 0.5 + (t - d) / (2.0 * aa)))

    pixels = bytearray(width * height * 4)
    idx = 0
    for y in range(height):
        py = y + 0.5
        t_grad = (py - y_min) / y_span
        yel = _lerp_rgb((252, 248, 42), (235, 224, 16), t_grad)
        org = _lerp_rgb((252, 138, 22), (228, 92, 10), t_grad)

        for x in range(width):
            px = x + 0.5
            d = min(
                _sdf_triangle(px, py, tri),
                _sdf_box(px, py, cx, shaft_cy, shaft_half_w, shaft_half_h),
            )
            if d > t_rim + aa:
                idx += 4
                continue

            c = (92.0, 62.0, 24.0, cov(d, t_rim) * 0.68)
            for thresh, rgb in ((t_cream, (252.0, 236.0, 172.0)), (t_brown, (116.0, 36.0, 8.0))):
                if (a := cov(d, thresh)) > 0.0:
                    c = _blend(c, (*rgb, a))

            if (a := cov(d, t_fill)) > 0.0:
                mix = cov(0.0, (px - pa_x) * diag_nx + (py - pa_y) * diag_ny)
                c = _blend(c, (*_lerp_rgb(yel, org, mix), a))

            pixels[idx : idx + 4] = bytes(
                (round(c[0]), round(c[1]), round(c[2]), round(c[3] * 255))
            )
            idx += 4

    return Image.frombytes('RGBA', (width, height), bytes(pixels))


def generate_dx_rating_image(
    rating: int,
    up_arrow: bool,
    style: str,
) -> Image.Image:
    canvas = Image.open(get_frame_path(rating, style)).convert('RGBA')
    _draw_digits(canvas, rating, Config.DX_RATING_RISING_DEFAULT_FONT_PATH)

    if up_arrow:
        arrow = _render_up_arrow()
        arrow_cy = 63 + (canvas.height - 128) // 2
        canvas.alpha_composite(
            arrow, (round(618 - arrow.width / 2), round(arrow_cy - arrow.height / 2))
        )

    return canvas
