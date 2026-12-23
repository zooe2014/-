"""Build the local SQLite database from schema.sql and seed.sql."""

from pathlib import Path
import argparse
import sqlite3
import sys


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from database.import_howtocook import import_recipes  # noqa: E402
from database.import_user_recipes import import_recipes as import_user_recipes  # noqa: E402
from database.import_generated_recipes import import_recipes as import_generated_recipes  # noqa: E402
from database.import_docx_recipes import import_recipes as import_docx_recipes  # noqa: E402
from database.import_docx_substitutions import import_substitutions as import_docx_substitutions  # noqa: E402
DB_PATH = ROOT / "data" / "菜就多煉.sqlite3"
SCHEMA_PATH = Path(__file__).with_name("schema.sql")
SEED_PATH = Path(__file__).with_name("seed.sql")
RECIPE_IMAGES_PATH = Path(__file__).with_name("recipe_images.sql")
RECIPE_SERVINGS_PATH = Path(__file__).with_name("recipe_servings.sql")
RECIPE_SEASONING_QUANTITIES_PATH = Path(__file__).with_name("recipe_seasoning_quantities.sql")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace the existing generated database file",
    )
    args = parser.parse_args()
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        if not args.force:
            raise SystemExit(f"{DB_PATH} already exists; pass --force to rebuild it")
        DB_PATH.unlink()

    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        connection.executescript(SEED_PATH.read_text(encoding="utf-8"))
        import_recipes(connection)
        import_user_recipes(connection)
        import_generated_recipes(connection)
        import_docx_recipes(connection)
        import_docx_substitutions(connection)
        connection.executescript(RECIPE_IMAGES_PATH.read_text(encoding="utf-8"))
        connection.executescript(RECIPE_SERVINGS_PATH.read_text(encoding="utf-8"))
        connection.executescript(RECIPE_SEASONING_QUANTITIES_PATH.read_text(encoding="utf-8"))
        for recipe_id, image_path in connection.execute(
            "SELECT id, image_path FROM recipes WHERE image_path IS NOT NULL"
        ).fetchall():
            original_name = Path(image_path).name
            optimized = ROOT / "web" / "static" / "images" / "recipes" / "optimized" / f"{original_name}.webp"
            if optimized.is_file():
                connection.execute(
                    "UPDATE recipes SET image_path = ? WHERE id = ?",
                    (f"/images/recipes/optimized/{original_name}.webp", recipe_id),
                )
        connection.commit()
    finally:
        connection.close()

    print(f"Built {DB_PATH}")


if __name__ == "__main__":
    main()
