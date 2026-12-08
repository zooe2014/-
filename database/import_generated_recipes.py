"""Create a fixed, deterministic batch of clearly labeled AI recipe drafts.

These are synthetic starting points, not source-verified or tested recipes.
They are stored once in SQLite and can be reviewed/edited like other records.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from database.import_user_recipes import migrate_nullable_servings
from database.recipe_exclusions import remove_excluded_recipes


def _mains(rows: list[tuple[str, str, str]]) -> list[tuple[str, str, str, str, str]]:
    """Expand slug/name/category rows to a standard two-serving amount and unit."""
    return [(slug, name, category, "4" if category == "蛋類" else "300", "piece" if category == "蛋類" else "g")
            for slug, name, category in rows]


CUISINES = {
    "taiwanese": {
        "styles": [
            ("三杯風味", "stir", [("soy-sauce", "15", "ml"), ("rice-wine", "15", "ml"), ("sesame-oil", "5", "ml"), ("sugar", "5", "g")]),
            ("蔥薑醬燒", "braise", [("soy-sauce", "15", "ml"), ("rice-wine", "10", "ml"), ("sugar", "5", "g")]),
            ("蒜香蠔油", "stir", [("oyster-sauce", "15", "ml"), ("soy-sauce", "5", "ml")]),
            ("沙茶快炒", "stir", [("satay-sauce", "15", "g"), ("soy-sauce", "5", "ml")]),
            ("麻油薑香", "braise", [("sesame-oil", "10", "ml"), ("rice-wine", "10", "ml"), ("soy-sauce", "5", "ml")]),
        ],
        "mains": _mains([
            ("chicken-thigh", "雞腿肉", "肉類"), ("chicken-wing", "雞翅", "肉類"), ("pork-belly", "豬五花", "肉類"),
            ("ground-pork", "豬絞肉", "肉類"), ("beef-slices", "牛肉片", "肉類"), ("sea-bass", "鱸魚", "水產"),
            ("shrimp", "蝦仁", "水產"), ("tofu", "板豆腐", "豆製品"), ("egg", "雞蛋", "蛋類"),
            ("cabbage", "高麗菜", "蔬菜"), ("eggplant", "茄子", "蔬菜"), ("oyster-mushroom", "杏鮑菇", "菇類"),
            ("rice-vermicelli", "米粉", "主食"), ("noodles", "麵條", "主食"), ("pumpkin", "南瓜", "蔬菜"),
        ]),
    },
    "japanese": {
        "styles": [
            ("照燒", "braise", [("soy-sauce", "15", "ml"), ("honey", "10", "g"), ("mirin", "10", "ml")]),
            ("味噌燒", "braise", [("miso", "15", "g"), ("mirin", "10", "ml")]),
            ("壽喜燒風味", "braise", [("soy-sauce", "15", "ml"), ("sugar", "8", "g"), ("rice-wine", "10", "ml")]),
            ("薑汁醬油", "stir", [("soy-sauce", "15", "ml"), ("rice-wine", "10", "ml"), ("sugar", "4", "g")]),
            ("柚香芝麻", "stir", [("soy-sauce", "10", "ml"), ("sesame-oil", "5", "ml"), ("vinegar", "10", "ml")]),
        ],
        "mains": _mains([
            ("chicken-thigh", "雞腿肉", "肉類"), ("salmon", "鮭魚", "水產"), ("pork-slices", "豬肉片", "肉類"),
            ("beef-slices", "牛肉片", "肉類"), ("shrimp", "蝦仁", "水產"), ("tofu", "板豆腐", "豆製品"),
            ("eggplant", "茄子", "蔬菜"), ("cabbage", "高麗菜", "蔬菜"), ("udon", "烏龍麵", "主食"),
            ("cooked-rice", "白飯", "主食"), ("shiitake", "香菇", "菇類"), ("potato", "馬鈴薯", "根莖類"),
            ("egg", "雞蛋", "蛋類"), ("broccoli", "花椰菜", "蔬菜"), ("mackerel", "鯖魚", "水產"),
        ]),
    },
    "korean": {
        "styles": [
            ("韓式辣醬", "stir", [("gochujang", "15", "g"), ("chili-flakes", "2", "g"), ("sugar", "5", "g")]),
            ("醬油蒜香", "braise", [("soy-sauce", "15", "ml"), ("sesame-oil", "5", "ml"), ("sugar", "5", "g")]),
            ("大醬燉煮", "braise", [("doenjang", "15", "g"), ("chili-flakes", "1", "g")]),
            ("辣炒風味", "stir", [("gochujang", "10", "g"), ("soy-sauce", "10", "ml"), ("rice-wine", "10", "ml")]),
            ("芝麻醬油", "stir", [("soy-sauce", "12", "ml"), ("sesame-oil", "8", "ml"), ("sesame-seeds", "3", "g")]),
        ],
        "mains": _mains([
            ("chicken-thigh", "雞腿肉", "肉類"), ("pork-belly", "豬五花", "肉類"), ("beef-slices", "牛肉片", "肉類"),
            ("tofu", "板豆腐", "豆製品"), ("kimchi", "泡菜", "醃漬物"), ("napa-cabbage", "大白菜", "蔬菜"),
            ("rice-cake", "韓式年糕", "主食"), ("egg", "雞蛋", "蛋類"), ("shrimp", "蝦仁", "水產"),
            ("shiitake", "香菇", "菇類"), ("potato", "馬鈴薯", "根莖類"), ("zucchini", "櫛瓜", "蔬菜"),
            ("spinach", "菠菜", "蔬菜"), ("pollock", "明太魚", "水產"), ("noodles", "麵條", "主食"),
        ]),
    },
    "western": {
        "styles": [
            ("檸檬香草", "stir", [("olive-oil", "10", "ml"), ("lemon-juice", "10", "ml"), ("dried-herbs", "1", "g")]),
            ("番茄香草", "braise", [("olive-oil", "8", "ml"), ("dried-herbs", "1", "g")]),
            ("蒜香奶油", "stir", [("butter", "12", "g"), ("black-pepper", "1", "g")]),
            ("蜂蜜芥末", "stir", [("honey", "10", "g"), ("mustard", "10", "g"), ("olive-oil", "5", "ml")]),
            ("黑胡椒奶香", "braise", [("cream", "40", "ml"), ("black-pepper", "1", "g"), ("salt", "2", "g")]),
        ],
        "mains": _mains([
            ("chicken-breast", "雞胸肉", "肉類"), ("chicken-wing", "雞翅", "肉類"), ("pork-chop", "豬排", "肉類"),
            ("ground-beef", "牛絞肉", "肉類"), ("salmon", "鮭魚", "水產"), ("shrimp", "蝦仁", "水產"),
            ("tofu", "板豆腐", "豆製品"), ("broccoli", "花椰菜", "蔬菜"), ("potato", "馬鈴薯", "根莖類"),
            ("pasta", "義大利麵", "主食"), ("button-mushroom", "蘑菇", "菇類"), ("eggplant", "茄子", "蔬菜"),
            ("egg", "雞蛋", "蛋類"), ("pumpkin", "南瓜", "蔬菜"), ("cauliflower", "白花椰菜", "蔬菜"),
        ]),
    },
}

SEASONINGS = {
    "satay-sauce": ("沙茶醬", "醬料", False), "mirin": ("味醂", "日式調味", False),
    "gochujang": ("韓式辣醬", "韓式調味", True), "doenjang": ("韓式大醬", "韓式調味", False),
    "sesame-seeds": ("白芝麻", "香料", False), "olive-oil": ("橄欖油", "油脂", False),
    "lemon-juice": ("檸檬汁", "酸味調味", False), "dried-herbs": ("綜合乾燥香草", "香料", False),
    "butter": ("奶油", "油脂", False), "mustard": ("芥末醬", "醬料", False),
    "cream": ("鮮奶油", "乳品調味", False),
}

COMMON_EXTRA_INGREDIENTS = [
    ("onion", "洋蔥", "蔬菜", "[]"),
    ("garlic", "蒜頭", "辛香料", '["大蒜"]'),
]


def _item_id(db: sqlite3.Connection, table: str, slug: str, name: str, category: str) -> int:
    found = db.execute(f"SELECT id FROM {table} WHERE slug=?", (slug,)).fetchone()
    if found:
        return int(found[0])
    found = db.execute(f"SELECT id FROM {table} WHERE name=?", (name,)).fetchone()
    if found:
        return int(found[0])
    if table == "ingredients":
        db.execute("INSERT INTO ingredients(slug,name,category) VALUES(?,?,?)", (slug, name, category))
    else:
        spicy = int(SEASONINGS.get(slug, ("", "", False))[2])
        db.execute("INSERT INTO seasonings(slug,name,category,is_spicy) VALUES(?,?,?,?)", (slug, name, category, spicy))
    return int(db.execute(f"SELECT id FROM {table} WHERE slug=?", (slug,)).fetchone()[0])


def _seasoning_id(db: sqlite3.Connection, slug: str) -> int:
    if slug in SEASONINGS:
        name, category, spicy = SEASONINGS[slug]
    else:
        row = db.execute("SELECT name,category,is_spicy FROM seasonings WHERE slug=?", (slug,)).fetchone()
        if row is None:
            raise ValueError(f"Missing seasoning catalog entry: {slug}")
        name, category, spicy = row
    return _item_id(db, "seasonings", slug, name, category)


def import_recipes(db: sqlite3.Connection) -> int:
    """Idempotently add 75 drafts in each requested cuisine category."""
    migrate_nullable_servings(db)
    pan_id = db.execute("SELECT id FROM equipment WHERE slug='frying-pan'").fetchone()[0]
    for slug, name, category, aliases in COMMON_EXTRA_INGREDIENTS:
        _item_id(db, "ingredients", slug, name, category)
    for slug, (name, category, spicy) in SEASONINGS.items():
        _item_id(db, "seasonings", slug, name, category)
        db.execute("UPDATE seasonings SET is_spicy=? WHERE slug=?", (int(spicy), slug))

    added = 0
    for cuisine, spec in CUISINES.items():
        for main_index, (main_slug, main_name, main_category, main_amount, main_unit) in enumerate(spec["mains"], 1):
            main_id = _item_id(db, "ingredients", main_slug, main_name, main_category)
            for style_index, (style, mode, style_seasonings) in enumerate(spec["styles"], 1):
                recipe_slug = f"generated-{cuisine}-{main_index:02d}-{style_index:02d}"
                if db.execute("SELECT 1 FROM recipes WHERE slug=?", (recipe_slug,)).fetchone():
                    continue
                recipe_name = f"{style}{main_name}"
                description = (
                    "AI生成草稿，尚未經來源查證或實測；請先核對食材、調味與熟度再使用。"
                    "用量為兩人份的初步建議，料理時間為估算，會受器具與食材大小影響。"
                )
                cook_time = 25 if mode == "stir" else 30
                cursor = db.execute(
                    """INSERT INTO recipes(slug,name,cuisine_type,description,cook_time_min,base_servings,source_name)
                       VALUES(?,?,?,?,?,2,?)""",
                    (recipe_slug, recipe_name, cuisine, description, cook_time, "AI 生成草稿（待人工確認）"),
                )
                rid = int(cursor.lastrowid)
                ingredients = [(main_id, main_amount, main_unit, "主要食材")]
                ingredients.append((_item_id(db, "ingredients", "onion", "洋蔥", "蔬菜"), "40", "g", "洋蔥切絲"))
                ingredients.append((_item_id(db, "ingredients", "garlic", "蒜頭", "辛香料"), "10", "g", "蒜頭切末"))
                if style == "番茄香草":
                    ingredients.append((_item_id(db, "ingredients", "tomato", "番茄", "蔬菜"), "120", "g", "番茄切丁"))
                ingredients.append((_item_id(db, "ingredients", "water", "水", "液體"), "60", "ml", "烹調用水"))
                for ingredient_id, amount, unit, note in ingredients:
                    db.execute("""INSERT INTO recipe_ingredients
                        (recipe_id,ingredient_id,quantity_value,unit,is_required,is_primary,preparation_note)
                        VALUES(?,?,?,?,1,?,?)""", (rid, ingredient_id, amount, unit, int(note == "主要食材"), note))

                seasoning_rows: dict[tuple[int, str], str] = {}
                oil_id = _seasoning_id(db, "cooking-oil")
                seasoning_rows[(oil_id, "ml")] = "10"
                for seasoning_slug, amount, unit in style_seasonings:
                    seasoning_id = _seasoning_id(db, seasoning_slug)
                    key = (seasoning_id, unit)
                    if key in seasoning_rows:
                        # Combine like units using exact Decimal arithmetic.
                        from decimal import Decimal
                        seasoning_rows[key] = str(Decimal(seasoning_rows[key]) + Decimal(amount))
                    else:
                        seasoning_rows[key] = amount
                for (seasoning_id, unit), amount in seasoning_rows.items():
                    db.execute("INSERT INTO recipe_seasonings(recipe_id,seasoning_id,quantity_value,unit) VALUES(?,?,?,?)",
                               (rid, seasoning_id, amount, unit))
                db.execute("INSERT INTO recipe_equipment(recipe_id,equipment_id,requirement_group) VALUES(?,?,1)", (rid, pan_id))
                steps = [
                    "洋蔥切絲、蒜頭切末；主要食材依種類清洗或擦乾，切成大小接近的份量。",
                    "平底鍋以中火加食用油，放入洋蔥和蒜頭炒香，再加入主要食材翻炒至表面變色。",
                    f"加入「{style}」調味料與60毫升水，轉中小火{('煮至醬汁略收' if mode == 'braise' else '翻炒至均勻裹上醬汁')}。",
                    "持續加熱至食材熟透、醬汁達到喜歡的濃度後盛盤。肉類、蛋與魚蝦需確認中心熟透；此草稿時間為估算，厚切食材請延長烹調。",
                ]
                db.executemany("INSERT INTO recipe_steps(recipe_id,step_number,instruction) VALUES(?,?,?)",
                               [(rid, number, instruction) for number, instruction in enumerate(steps, 1)])
                added += 1
    remove_excluded_recipes(db)
    return added


def main() -> None:
    from database.import_user_recipes import DB_PATH

    db = sqlite3.connect(DB_PATH)
    try:
        db.execute("PRAGMA foreign_keys=OFF")
        added = import_recipes(db)
        db.execute("PRAGMA foreign_keys=ON")
        problems = db.execute("PRAGMA foreign_key_check").fetchall()
        if problems:
            raise RuntimeError(f"Foreign key check failed: {problems}")
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    print(f"新增 {added} 道生成草稿。" if added else "300 道生成草稿已存在，未重複匯入。")


if __name__ == "__main__":
    main()
