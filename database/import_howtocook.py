"""Safely add selected HowToCook recipes to an existing SQLite database."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from database.recipe_exclusions import remove_excluded_recipes  # noqa: E402

DATABASE_PATH = PROJECT_ROOT / "data" / "菜就多煉.sqlite3"
SOURCE_NAME = "Anduin2017/HowToCook"
SOURCE_URL = (
    "https://github.com/Anduin2017/HowToCook/blob/master/"
    "dishes/vegetable_dish/菠菜炒鸡蛋/菠菜炒鸡蛋.md"
)
SOURCE_LICENSE = "Unlicense"
REPOSITORY_URL = "https://github.com/Anduin2017/HowToCook/blob/master/"


def _ensure_source_columns(connection: sqlite3.Connection) -> None:
    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(recipes)")
    }
    for column in ("source_name", "source_url", "source_license"):
        if column not in columns:
            connection.execute(f"ALTER TABLE recipes ADD COLUMN {column} TEXT")


def import_recipes(connection: sqlite3.Connection) -> int:
    """Import source-backed recipes idempotently without replacing user data."""
    _ensure_source_columns(connection)
    _add_catalog_item(connection, "ingredients", "milk", "牛奶", "乳品", ["鮮奶"])
    _add_catalog_item(connection, "ingredients", "ginger", "薑", "辛香料", ["生薑", "薑片"])
    _add_catalog_item(connection, "ingredients", "starch", "澱粉", "粉類", [])
    _add_catalog_item(connection, "seasonings", "chicken-bouillon", "雞精", "基礎調味", [])
    _add_catalog_item(connection, "seasonings", "vinegar", "醋", "醋類", [])
    _add_catalog_item(connection, "seasonings", "chili-oil", "辣椒油", "辛香調味", [], is_spicy=True)

    imported = 0
    imported += _import_one(
        connection,
        slug="howtocook-spinach-egg",
        name="菠菜炒蛋（HowToCook）",
        path="dishes/vegetable_dish/菠菜炒鸡蛋/菠菜炒鸡蛋.md",
        description="依來源食譜整理的一人份菠菜炒蛋；材料數量與操作步驟取自原始資料。",
        cook_time=15,
        servings=1,
        ingredients=[("spinach", "350", "g", "菠菜"), ("egg", "2", "piece", "雞蛋"), ("water", "100", "ml", "")],
        seasonings=[("cooking-oil", "15", "ml", "食用油"), ("salt", "5", "g", "鹽")],
        equipment=[(2, 1), (3, 1), (5, 2)],
        steps=[
            "菠菜去根洗淨，瀝乾後汆燙。",
            "雞蛋打入碗中，攪拌均勻。",
            "熱鍋，加入 10 毫升食用油。",
            "油熱後倒入蛋液，中火翻炒約 15 秒；先煎成蛋餅，再用鍋鏟切成小塊。",
            "熄火，將蛋塊盛出；不用洗鍋。",
            "重新開火，倒入剩餘 5 毫升食用油；油熱後放入菠菜，大火翻炒約 15 秒，再加入蛋塊拌勻。",
            "加入 5 克鹽和 100 毫升飲用水，大火翻炒約 10 秒。",
            "熄火，盛盤。",
        ],
    )
    imported += _import_one(
        connection,
        slug="howtocook-creamy-scrambled-eggs",
        name="牛奶滑蛋（HowToCook）",
        path="dishes/vegetable_dish/炒滑蛋/炒滑蛋.md",
        description="依來源食譜整理的牛奶滑蛋；來源份量為 4 顆蛋、30 毫升牛奶與 10 毫升油。",
        cook_time=5,
        servings=1,
        ingredients=[("egg", "4", "piece", "雞蛋"), ("milk", "30", "ml", "牛奶")],
        seasonings=[("cooking-oil", "10", "ml", "食用油")],
        equipment=[(2, 1), (3, 1), (5, 2)],
        steps=[
            "雞蛋加入牛奶與 5 毫升食用油，攪拌均勻備用。",
            "平底鍋大火加熱約 30 秒，加入剩餘 5 毫升食用油。",
            "再加熱約 30 秒後轉小火，倒入蛋液。",
            "靜置 5 秒後，用鍋鏟將蛋液從鍋邊緩慢推向中間。",
            "翻炒至雞蛋大致凝固後熄火，盛盤。",
        ],
    )
    imported += _import_one(
        connection,
        slug="howtocook-tomato-tofu-soup",
        name="番茄豆腐蛋花湯（HowToCook）",
        path="dishes/vegetable_dish/西红柿豆腐汤羹/西红柿豆腐汤羹.md",
        description="依來源食譜整理的一份番茄豆腐湯羹；保留來源列出的材料與用量。",
        cook_time=15,
        servings=1,
        ingredients=[
            ("tomato", "1", "piece", "番茄；來源未提供克數"),
            ("egg", "1", "piece", "雞蛋"),
            ("tofu", "100", "g", "豆腐"),
            ("starch", "5", "g", "澱粉"),
            ("scallion", "0.5", "piece", "青蔥"),
            ("ginger", "1", "piece", "薑片"),
            ("water", "350", "ml", "開水"),
        ],
        seasonings=[("cooking-oil", "5", "ml", "食用油"), ("salt", "2", "g", "鹽"), ("chicken-bouillon", "2", "g", "雞精")],
        equipment=[(2, 1), (3, 1), (6, 2)],
        steps=[
            "番茄切小丁，雞蛋打入碗中攪拌，豆腐切塊備用。",
            "鍋中加油，放入薑片約 5 秒，再倒入番茄翻炒約 30 秒。",
            "加入 350 毫升開水；湯水煮開後約 60 秒，倒入蛋液與豆腐塊。",
            "湯水重新煮開後，加入水澱粉，沿同一方向攪拌 2 圈。",
            "加入雞精、鹽與青蔥，約 30 秒後起鍋。",
        ],
    )
    imported += _import_one(
        connection,
        slug="howtocook-cold-tofu",
        name="涼拌豆腐（HowToCook）",
        path="dishes/vegetable_dish/凉拌豆腐.md",
        description="依來源食譜整理的一人份涼拌豆腐；蒜頭份量保留原文範圍註記。",
        cook_time=10,
        servings=1,
        ingredients=[
            ("tofu", "250", "g", "豆腐"),
            ("scallion", "10", "g", "切蔥花"),
            ("garlic", "2", "piece", "來源原文為 2–3 瓣"),
            ("water", "500", "ml", "煮豆腐用水"),
        ],
        seasonings=[("soy-sauce", "15", "ml", "生抽"), ("sesame-oil", "5", "ml", "香油")],
        optional_seasonings=[
            ("vinegar", "5", "ml", "醋（可選）"),
            ("sugar", "2", "g", "白糖（可選）"),
            ("chili-oil", "5", "ml", "辣椒油（可選）"),
        ],
        equipment=[(2, 1), (3, 1), (6, 2)],
        steps=[
            "豆腐切成約 2 公分見方的小塊備用。",
            "鍋中加入 500 毫升飲用水，大火煮滾。",
            "放入豆腐煮 1–2 分鐘，撈出瀝乾後放入碗中。",
            "青蔥洗淨切成蔥花；大蒜去皮切末。",
            "小碗中加入 15 毫升醬油、5 毫升香油；可選擇加入 5 毫升醋與 2 克白糖。",
            "加入蒜末並攪拌均勻，讓白糖溶解。",
            "將醬汁均勻淋在豆腐上，撒上蔥花。",
            "可依喜好淋上 5 毫升辣椒油，輕輕拌勻即可食用。",
        ],
    )
    remove_excluded_recipes(connection)
    return imported


def _add_catalog_item(
    connection: sqlite3.Connection,
    table: str,
    slug: str,
    name: str,
    category: str,
    aliases: list[str],
    is_spicy: bool = False,
) -> None:
    if table == "ingredients":
        connection.execute(
            "INSERT OR IGNORE INTO ingredients (slug, name, category, aliases_json) VALUES (?, ?, ?, ?)",
            (slug, name, category, json.dumps(aliases, ensure_ascii=False)),
        )
    else:
        connection.execute(
            "INSERT OR IGNORE INTO seasonings (slug, name, category, is_spicy) VALUES (?, ?, ?, ?)",
            (slug, name, category, int(is_spicy)),
        )


def _import_one(
    connection: sqlite3.Connection,
    *,
    slug: str,
    name: str,
    path: str,
    description: str,
    cook_time: int,
    servings: int,
    ingredients: list[tuple[str, str, str, str]],
    seasonings: list[tuple[str, str, str, str]],
    equipment: list[tuple[int, int]],
    steps: list[str],
    optional_seasonings: list[tuple[str, str, str, str]] | None = None,
) -> int:
    if connection.execute("SELECT 1 FROM recipes WHERE slug = ?", (slug,)).fetchone():
        return 0
    cursor = connection.execute(
        """INSERT INTO recipes
           (slug, name, cuisine_type, description, cook_time_min, base_servings,
            source_name, source_url, source_license)
           VALUES (?, ?, 'chinese', ?, ?, ?, ?, ?, ?)""",
        (slug, name, description, cook_time, servings, SOURCE_NAME, REPOSITORY_URL + path, SOURCE_LICENSE),
    )
    recipe_id = cursor.lastrowid
    for ingredient_slug, quantity, unit, note in ingredients:
        ingredient_id = _ingredient_id(connection, ingredient_slug)
        connection.execute(
            """INSERT INTO recipe_ingredients
               (recipe_id, ingredient_id, quantity_value, unit, is_required, is_primary, preparation_note)
               VALUES (?, ?, ?, ?, 1, ?, ?)""",
            (recipe_id, ingredient_id, quantity, unit, int(ingredient_slug in {"spinach", "tomato", "egg", "tofu"}), note or None),
        )
    for seasoning_slug, quantity, unit, note in seasonings + (optional_seasonings or []):
        seasoning_id = connection.execute("SELECT id FROM seasonings WHERE slug = ?", (seasoning_slug,)).fetchone()
        if not seasoning_id:
            raise RuntimeError(f"資料庫缺少必要調味料：{seasoning_slug}")
        connection.execute(
            """INSERT INTO recipe_seasonings
               (recipe_id, seasoning_id, quantity_value, unit, is_required, taste_adjustable)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                recipe_id,
                seasoning_id[0],
                quantity,
                unit,
                int(seasoning_slug not in {"vinegar", "sugar", "chili-oil"}),
                int(seasoning_slug == "salt"),
            ),
        )
    connection.executemany(
        "INSERT INTO recipe_equipment (recipe_id, equipment_id, requirement_group) VALUES (?, ?, ?)",
        [(recipe_id, equipment_id, group) for equipment_id, group in equipment],
    )
    connection.executemany(
        "INSERT INTO recipe_steps (recipe_id, step_number, instruction) VALUES (?, ?, ?)",
        [(recipe_id, number, instruction) for number, instruction in enumerate(steps, 1)],
    )
    return 1


def _ingredient_id(connection: sqlite3.Connection, slug: str) -> int:
    row = connection.execute("SELECT id FROM ingredients WHERE slug = ?", (slug,)).fetchone()
    if not row:
        raise RuntimeError(f"資料庫缺少必要食材：{slug}")
    return row[0]


def main() -> None:
    if not DATABASE_PATH.exists():
        raise SystemExit(f"找不到資料庫：{DATABASE_PATH}")
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        imported = import_recipes(connection)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    print(f"這次新增 {imported} 道 HowToCook 食譜。" if imported else "HowToCook 食譜已存在，未重複匯入。")


if __name__ == "__main__":
    main()
