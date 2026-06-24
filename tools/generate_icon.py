"""Generate the application icon (assets/icon.ico) for Picture Slideshow.

Design: rounded teal square + white play triangle.
Matches the app's blue→cyan theme and conveys "play slideshow" semantics.

Run from project root: py -3.14 tools/generate_icon.py
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_ICO = PROJECT_ROOT / "assets" / "icon.ico"
OUTPUT_PNG = PROJECT_ROOT / "assets" / "icon.png"

# Colors (matches app theme)
TEAL = (33, 147, 176)        # #2193b0 — primary
CYAN = (109, 213, 237)       # #6dd5ed — secondary
WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)

SIZE = 512                   # Source canvas (high-res for downscaling)
CORNER_RADIUS = 96           # Rounded square radius


def _draw_gradient_rect(draw: ImageDraw.ImageDraw, size: int,
                        color_a: tuple, color_b: tuple) -> None:
    """Draw a rounded rectangle filled with a diagonal gradient by per-pixel fill.

    PIL's rounded_rectangle doesn't support gradients natively, so we manually
    fill the rectangle pixel-by-pixel along the diagonal angle.
    """
    import math
    angle_rad = math.radians(135)  # top-left → bottom-right
    cx, cy = size / 2.0, size / 2.0
    # Maximum projected distance from center along the gradient direction
    max_proj = abs(size / 2.0 * math.cos(angle_rad)) + abs(size / 2.0 * math.sin(angle_rad))

    # Create a temporary RGBA image for the gradient
    grad = Image.new("RGBA", (size, size), TRANSPARENT)
    grad_pixels = grad.load()
    for y in range(size):
        for x in range(size):
            # Project pixel onto gradient direction
            proj = (x - cx) * math.cos(angle_rad) + (y - cy) * math.sin(angle_rad)
            t = (proj / max_proj) + 0.5
            t = max(0.0, min(1.0, t))
            r = int(color_a[0] * (1 - t) + color_b[0] * t)
            g = int(color_a[1] * (1 - t) + color_b[1] * t)
            b = int(color_a[2] * (1 - t) + color_b[2] * t)
            grad_pixels[x, y] = (r, g, b, 255)

    # Apply rounded-square mask
    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([(0, 0), (size - 1, size - 1)],
                                radius=CORNER_RADIUS, fill=255)
    # Composite the gradient onto transparent canvas using the rounded mask
    out = Image.new("RGBA", (size, size), TRANSPARENT)
    out.paste(grad, (0, 0), mask)
    draw._image.paste(out, (0, 0), out)


def build_icon() -> Image.Image:
    """Construct the 512×512 app icon as a PIL Image."""
    img = Image.new("RGBA", (SIZE, SIZE), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # Gradient-filled rounded square
    _draw_gradient_rect(draw, SIZE, TEAL, CYAN)

    # White play triangle (slightly right of center for optical balance)
    triangle = [
        (SIZE * 0.38, SIZE * 0.28),
        (SIZE * 0.38, SIZE * 0.72),
        (SIZE * 0.70, SIZE * 0.50),
    ]
    draw.polygon(triangle, fill=WHITE)

    # Subtle inner ring (frosted depth) — optional, skip for cleanliness
    return img


def main() -> None:
    OUTPUT_ICO.parent.mkdir(parents=True, exist_ok=True)
    icon = build_icon()
    icon.save(OUTPUT_PNG, format="PNG")
    # .ico with multiple resolutions — Windows picks the best fit at runtime
    icon.save(
        OUTPUT_ICO,
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64),
               (128, 128), (256, 256)],
    )
    print(f"Generated: {OUTPUT_PNG}")
    print(f"Generated: {OUTPUT_ICO}")


if __name__ == "__main__":
    main()