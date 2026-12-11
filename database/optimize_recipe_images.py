"""Create compact WebP derivatives for recipe photos while retaining originals."""

from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parent.parent
IMAGE_DIR = ROOT / "web" / "static" / "images" / "recipes"
OUTPUT_DIR = IMAGE_DIR / "optimized"
SUPPORTED = {".jpg", ".jpeg", ".png"}
MAX_SIZE = (1200, 1200)


def optimize_recipe_images() -> tuple[int, int, int]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    count = original_bytes = optimized_bytes = 0
    for source in IMAGE_DIR.iterdir():
        if not source.is_file() or source.suffix.lower() not in SUPPORTED:
            continue
        target = OUTPUT_DIR / f"{source.name}.webp"
        with Image.open(source) as image:
            image = ImageOps.exif_transpose(image)
            image.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA" if "transparency" in image.info else "RGB")
            image.save(target, "WEBP", quality=78, method=6)
        count += 1
        original_bytes += source.stat().st_size
        optimized_bytes += target.stat().st_size
    return count, original_bytes, optimized_bytes


if __name__ == "__main__":
    total, before, after = optimize_recipe_images()
    saved = 100 * (1 - after / before) if before else 0
    print(f"Optimized {total} images: {before / 1_000_000:.1f} MB -> {after / 1_000_000:.1f} MB ({saved:.1f}% smaller)")
