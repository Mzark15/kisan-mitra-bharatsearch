from pathlib import Path
from PIL import Image, ImageOps
import random
import json

SOURCE = (
    Path.home()
    / ".cache/kagglehub/competitions"
    / "paddy-disease-classification/train_images"
)

DESTINATION = (
    Path(__file__).resolve().parents[1]
    / "frontend/assets/images"
)

IMAGES_PER_CATEGORY = 3

random.seed(42)

manifest = {}

for category in sorted(SOURCE.iterdir()):

    if not category.is_dir():
        continue

    images = sorted([
        path for path in category.iterdir()
        if path.suffix.lower() in (
            ".jpg", ".jpeg", ".png"
        )
    ])

    if not images:
        continue

    selected = random.sample(
        images,
        min(IMAGES_PER_CATEGORY, len(images))
    )

    output_dir = DESTINATION / category.name

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    manifest[category.name] = []

    for index, source_image in enumerate(
        selected, start=1
    ):

        filename = f"sample_{index}.jpg"

        output_path = output_dir / filename

        with Image.open(source_image) as image:

            image = ImageOps.exif_transpose(image)
            image = image.convert("RGB")

            image.thumbnail(
                (640, 640),
                Image.Resampling.LANCZOS
            )

            image.save(
                output_path,
                "JPEG",
                quality=85,
                optimize=True
            )

        manifest[category.name].append({
            "image": (
                f"assets/images/"
                f"{category.name}/{filename}"
            ),
            "original_file": source_image.name,
            "category": category.name,
            "source": (
                "Kaggle Paddy Disease Classification"
            ),
            "review_status": "pending"
        })

    print(
        f"{category.name}: "
        f"{len(selected)} images prepared"
    )

with open(
    DESTINATION / "manifest.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        manifest,
        file,
        indent=2,
        ensure_ascii=False
    )

print("\nImage preparation complete!")
print("Total categories:", len(manifest))
print(
    "Total images:",
    sum(len(items) for items in manifest.values())
)
