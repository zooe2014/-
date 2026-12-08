"""Remove recipe records explicitly marked for exclusion by the user."""

from pathlib import Path
import sqlite3


EXCLUSIONS_PATH = Path(__file__).with_name("recipe_exclusions.txt")
EXCLUDED_SLUGS = {
    line.strip()
    for line in EXCLUSIONS_PATH.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.lstrip().startswith("#")
}


def remove_excluded_recipes(connection: sqlite3.Connection) -> int:
    """Delete excluded recipes and their dependent rows, even with FK checks off."""
    if not EXCLUDED_SLUGS:
        return 0
    placeholders = ",".join("?" for _ in EXCLUDED_SLUGS)
    recipe_ids = [
        row[0]
        for row in connection.execute(
            f"SELECT id FROM recipes WHERE slug IN ({placeholders})",
            tuple(sorted(EXCLUDED_SLUGS)),
        )
    ]
    if not recipe_ids:
        return 0
    recipe_placeholders = ",".join("?" for _ in recipe_ids)
    for table in (
        "recipe_ingredients",
        "recipe_seasonings",
        "recipe_equipment",
        "recipe_steps",
        "recipe_favorites",
    ):
        connection.execute(
            f"DELETE FROM {table} WHERE recipe_id IN ({recipe_placeholders})",
            recipe_ids,
        )
    connection.execute(
        f"DELETE FROM recipes WHERE id IN ({recipe_placeholders})",
        recipe_ids,
    )
    return len(recipe_ids)
