"""Generate SheetPlotter brand logo assets (SVG, PNG, and multi-res ICO)."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

BG_COBALT = (20, 38, 74, 255)        # #14264A
BORDER_COBALT = (35, 61, 112, 255)   # #233D70
GRID_COBALT = (31, 53, 97, 255)      # #1F3561
BAR_BLUE_MUTED = (96, 165, 250, 56)  # #60A5FA @ ~22%
BAR_SKY_MUTED = (56, 189, 248, 66)   # #38BDF8 @ ~26%
BAR_BLUE_BRIGHT = (96, 165, 250, 76) # #60A5FA @ ~30%
OFF_WHITE = (248, 250, 252, 255)     # #F8FAFC
SKY_ACCENT = (56, 189, 248, 255)     # #38BDF8

ICO_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]

POLYLINE_POINTS = [
    (112.0, 344.0),
    (208.0, 264.0),
    (296.0, 296.0),
    (400.0, 136.0),
]


def build_svg() -> str:
    """Return the 512x512 vector SVG markup for the SheetPlotter logo."""
    pts_str = " ".join(f"{int(x)},{int(y)}" for x, y in POLYLINE_POINTS)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <!-- Rounded-square deep cobalt tile -->
  <rect x="16" y="16" width="480" height="480" rx="104" ry="104" fill="#14264A"/>
  <!-- Subtle inner border -->
  <rect x="26" y="26" width="460" height="460" rx="94" ry="94" fill="none" stroke="#233D70" stroke-width="6"/>

  <!-- Technical spreadsheet gridlines -->
  <g stroke="#1F3561" stroke-width="6" stroke-linecap="round">
    <line x1="144" y1="88" x2="144" y2="424"/>
    <line x1="256" y1="88" x2="256" y2="424"/>
    <line x1="368" y1="88" x2="368" y2="424"/>
    <line x1="88" y1="152" x2="424" y2="152"/>
    <line x1="88" y1="256" x2="424" y2="256"/>
    <line x1="88" y1="360" x2="424" y2="360"/>
  </g>

  <!-- 3 subtle vertical bars -->
  <rect x="108" y="304" width="60" height="104" rx="10" fill="#60A5FA" fill-opacity="0.22"/>
  <rect x="226" y="236" width="60" height="172" rx="10" fill="#38BDF8" fill-opacity="0.26"/>
  <rect x="344" y="168" width="60" height="240" rx="10" fill="#60A5FA" fill-opacity="0.30"/>

  <!-- Ascending precision polyline -->
  <polyline points="{pts_str}" fill="none" stroke="#F8FAFC" stroke-width="32" stroke-linecap="round" stroke-linejoin="round"/>

  <!-- Crisp data nodes -->
  <circle cx="112" cy="344" r="24" fill="#38BDF8"/>
  <circle cx="112" cy="344" r="12" fill="#F8FAFC"/>

  <circle cx="208" cy="264" r="24" fill="#38BDF8"/>
  <circle cx="208" cy="264" r="12" fill="#F8FAFC"/>

  <circle cx="296" cy="296" r="24" fill="#38BDF8"/>
  <circle cx="296" cy="296" r="12" fill="#F8FAFC"/>

  <circle cx="400" cy="136" r="30" fill="#38BDF8"/>
  <circle cx="400" cy="136" r="15" fill="#F8FAFC"/>
</svg>
"""


def _draw_thick_polyline(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[float, float]],
    width: float,
    fill: tuple[int, int, int, int],
) -> None:
    """Draw a smooth round-capped, round-joined polyline on a Pillow ImageDraw."""
    r = width / 2.0
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        dx = x2 - x1
        dy = y2 - y1
        length = math.hypot(dx, dy)
        if length == 0:
            continue
        nx = -dy / length * r
        ny = dx / length * r
        draw.polygon(
            [
                (x1 + nx, y1 + ny),
                (x2 + nx, y2 + ny),
                (x2 - nx, y2 - ny),
                (x1 - nx, y1 - ny),
            ],
            fill=fill,
        )
    for x, y in points:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def render_png(size: int = 512) -> Image.Image:
    """Render the SheetPlotter logo on a 1024x1024 supersampled canvas and downsample."""
    canvas_size = 1024
    s = canvas_size / 512.0

    base = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(base)

    # Rounded-square deep cobalt tile
    draw.rounded_rectangle(
        (16 * s, 16 * s, 496 * s, 496 * s),
        radius=104 * s,
        fill=BG_COBALT,
    )
    # Subtle inner border
    draw.rounded_rectangle(
        (26 * s, 26 * s, 486 * s, 486 * s),
        radius=94 * s,
        outline=BORDER_COBALT,
        width=int(6 * s),
    )

    # Technical spreadsheet gridlines
    grid_w = int(6 * s)
    for gx in (144, 256, 368):
        draw.line((gx * s, 88 * s, gx * s, 424 * s), fill=GRID_COBALT, width=grid_w)
    for gy in (152, 256, 360):
        draw.line((88 * s, gy * s, 424 * s, gy * s), fill=GRID_COBALT, width=grid_w)

    # 3 subtle vertical bars (alpha-composited on separate layer for true translucency)
    bars_layer = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    bars_draw = ImageDraw.Draw(bars_layer)
    bars_draw.rounded_rectangle((108 * s, 304 * s, 168 * s, 408 * s), radius=10 * s, fill=BAR_BLUE_MUTED)
    bars_draw.rounded_rectangle((226 * s, 236 * s, 286 * s, 408 * s), radius=10 * s, fill=BAR_SKY_MUTED)
    bars_draw.rounded_rectangle((344 * s, 168 * s, 404 * s, 408 * s), radius=10 * s, fill=BAR_BLUE_BRIGHT)
    base = Image.alpha_composite(base, bars_layer)

    # Ascending precision polyline & crisp nodes
    fg_draw = ImageDraw.Draw(base)
    scaled_pts = [(x * s, y * s) for x, y in POLYLINE_POINTS]
    _draw_thick_polyline(fg_draw, scaled_pts, width=32 * s, fill=OFF_WHITE)

    for idx, (px, py) in enumerate(scaled_pts):
        outer_r = (30 if idx == len(scaled_pts) - 1 else 24) * s
        inner_r = (15 if idx == len(scaled_pts) - 1 else 12) * s
        fg_draw.ellipse((px - outer_r, py - outer_r, px + outer_r, py + outer_r), fill=SKY_ACCENT)
        fg_draw.ellipse((px - inner_r, py - inner_r, px + inner_r, py + inner_r), fill=OFF_WHITE)

    return base.resize((size, size), resample=Image.Resampling.LANCZOS)


def main() -> int:
    """Generate SVG, PNG, and multi-resolution ICO logo assets."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    svg_path = ASSETS_DIR / "logo.svg"
    png_path = ASSETS_DIR / "logo.png"
    ico_path = ASSETS_DIR / "logo.ico"

    svg_path.write_text(build_svg(), encoding="utf-8")

    png_img = render_png(512)
    png_img.save(png_path, format="PNG")
    png_img.save(ico_path, format="ICO", sizes=ICO_SIZES)

    print(f"Generated {svg_path}")
    print(f"Generated {png_path}")
    print(f"Generated {ico_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
