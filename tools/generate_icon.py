"""
Generate deterministic icon assets for CCM2W.

Dependencies:
    pip install pillow
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = []
    if bold:
        candidates.extend(
            [
                "C:/Windows/Fonts/segoeuib.ttf",
                "C:/Windows/Fonts/arialbd.ttf",
            ]
        )
    candidates.extend(
        [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    )

    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def rounded_rectangle_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def create_icon(size: int = 512) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gradient = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gradient_pixels = gradient.load()

    top = (16, 108, 189)
    bottom = (72, 177, 188)
    for y in range(size):
        ratio = y / max(size - 1, 1)
        r = int(top[0] * (1 - ratio) + bottom[0] * ratio)
        g = int(top[1] * (1 - ratio) + bottom[1] * ratio)
        b = int(top[2] * (1 - ratio) + bottom[2] * ratio)
        for x in range(size):
            gradient_pixels[x, y] = (r, g, b, 255)

    mask = rounded_rectangle_mask(size, radius=size // 6)
    gradient.putalpha(mask)
    canvas.alpha_composite(gradient)

    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle(
        (size * 0.17, size * 0.12, size * 0.78, size * 0.84),
        radius=size * 0.06,
        fill=(0, 0, 0, 70),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=size * 0.025))
    canvas.alpha_composite(shadow)

    draw = ImageDraw.Draw(canvas)

    page_left = size * 0.16
    page_top = size * 0.10
    page_right = size * 0.76
    page_bottom = size * 0.82
    fold = size * 0.12

    draw.rounded_rectangle(
        (page_left, page_top, page_right, page_bottom),
        radius=size * 0.055,
        fill=(248, 251, 255, 255),
    )

    draw.polygon(
        [
            (page_right - fold, page_top),
            (page_right, page_top),
            (page_right, page_top + fold),
        ],
        fill=(210, 227, 245, 255),
    )

    draw.line(
        [
            (page_right - fold, page_top),
            (page_right - fold, page_top + fold * 0.78),
            (page_right, page_top + fold * 0.78),
        ],
        fill=(153, 185, 214, 255),
        width=max(3, size // 96),
    )

    line_color = (179, 204, 227, 255)
    for offset in range(0, 4):
        y = page_top + size * (0.20 + 0.10 * offset)
        draw.line(
            [(page_left + size * 0.10, y), (page_right - size * 0.10, y)],
            fill=line_color,
            width=max(3, size // 85),
        )

    table_color = (16, 108, 189, 255)
    grid_left = page_left + size * 0.12
    grid_top = page_top + size * 0.40
    grid_right = page_left + size * 0.46
    grid_bottom = page_top + size * 0.63
    draw.rounded_rectangle(
        (grid_left, grid_top, grid_right, grid_bottom),
        radius=size * 0.012,
        outline=table_color,
        width=max(4, size // 72),
    )
    col_one = grid_left + (grid_right - grid_left) * 0.42
    row_one = grid_top + (grid_bottom - grid_top) * 0.33
    row_two = grid_top + (grid_bottom - grid_top) * 0.67
    draw.line([(col_one, grid_top), (col_one, grid_bottom)], fill=table_color, width=max(4, size // 96))
    draw.line([(grid_left, row_one), (grid_right, row_one)], fill=table_color, width=max(4, size // 96))
    draw.line([(grid_left, row_two), (grid_right, row_two)], fill=table_color, width=max(4, size // 96))

    accent_box = (
        size * 0.54,
        size * 0.55,
        size * 0.88,
        size * 0.87,
    )
    draw.rounded_rectangle(
        accent_box,
        radius=size * 0.09,
        fill=(12, 82, 143, 255),
    )

    font = load_font(int(size * 0.19), bold=True)
    draw.text(
        (size * 0.705, size * 0.705),
        "W",
        font=font,
        fill=(255, 255, 255, 255),
        anchor="mm",
    )

    formula_font = load_font(int(size * 0.085), bold=True)
    draw.text(
        (size * 0.70, size * 0.40),
        "∑",
        font=formula_font,
        fill=(16, 108, 189, 255),
        anchor="mm",
    )

    return canvas


def main() -> None:
    project_dir = Path(__file__).resolve().parents[1]
    assets_dir = project_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    image = create_icon()
    png_path = assets_dir / "ccm2w.png"
    ico_path = assets_dir / "ccm2w.ico"

    image.save(png_path)
    image.save(ico_path, sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])

    print(f"Generated: {png_path}")
    print(f"Generated: {ico_path}")


if __name__ == "__main__":
    main()
