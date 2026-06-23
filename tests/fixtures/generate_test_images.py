"""Generate test images for the slideshow test suite.

Run once: python tests/fixtures/generate_test_images.py
Commits the generated PNGs to the repo.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "images"
OUT.mkdir(exist_ok=True)

COLORS = [
    ("red", (255, 0, 0)),
    ("green", (0, 255, 0)),
    ("blue", (0, 0, 255)),
    ("yellow", (255, 255, 0)),
    ("cyan", (0, 255, 255)),
    ("magenta", (255, 0, 255)),
    ("orange", (255, 165, 0)),
    ("purple", (128, 0, 128)),
    ("black", (0, 0, 0)),
    ("white", (255, 255, 255)),
]

SIZES = [(1920, 1080), (1080, 1920), (800, 600), (3840, 2160)]


def make_image(name: str, color: tuple, size: tuple) -> Path:
    img = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(img)
    text = f"{name}\n{size[0]}x{size[1]}"
    try:
        font = ImageFont.truetype("arial.ttf", 80)
    except OSError:
        font = ImageFont.load_default()
    draw.text((50, 50), text, fill=(255, 255, 255) if sum(color) < 300 else (0, 0, 0), font=font)
    out = OUT / f"{name}.png"
    img.save(out)
    return out


def main():
    count = 0
    for i, (name, color) in enumerate(COLORS):
        size = SIZES[i % len(SIZES)]
        make_image(name, color, size)
        count += 1
    print(f"Generated {count} test images in {OUT}")


if __name__ == "__main__":
    main()
