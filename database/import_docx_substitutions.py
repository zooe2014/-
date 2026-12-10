"""Import recipe-scoped ingredient and seasoning substitutes from the provided document."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from database.import_docx_recipes import _clean_name, _slug

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "database" / "user_recipe_substitutions.json"
SEPARATORS = re.compile(r"[／/]")
SUBSTITUTE_ALIASES = {
    "鮮奶油內餡": "鮮奶油", "韓式冬粉": "冬粉", "牛": "牛肉", "牛五花": "牛肉",
    "五花肉": "豬肉", "豬五花": "豬肉", "梅花肉": "豬肉", "梅花肉塊": "豬肉",
    "梅花豬": "豬肉", "豬肉塊": "豬肉", "牛肉片": "牛肉", "豬肉片": "豬肉",
    "雞腿肉": "雞肉", "雞腿排": "雞肉", "雞肉丁": "雞肉", "雞肉絲": "雞肉",
    "雞胸肉絲": "雞肉", "雞絞肉": "雞肉", "純豬絞肉": "豬肉",
}


def _canonical(value: str) -> str:
    clean = _clean_name(value.strip())
    return SUBSTITUTE_ALIASES.get(clean, clean)


def _catalog_id(db: sqlite3.Connection, kind: str, name: str) -> int:
    table = "ingredients" if kind == "ingredient" else "seasonings"
    row = db.execute(f"SELECT id FROM {table} WHERE name=?", (name,)).fetchone()
    if row:
        return int(row[0])
    prefix = "i" if kind == "ingredient" else "s"
    slug = _slug(prefix, name)
    n = 1
    while db.execute(f"SELECT 1 FROM {table} WHERE slug=?", (slug,)).fetchone():
        slug = f"{_slug(prefix, name)}-{n}"
        n += 1
    category = "替代食材" if kind == "ingredient" else "替代調味料"
    db.execute(f"INSERT OR IGNORE INTO {table}(slug,name,category) VALUES(?,?,?)", (slug, name, category))
    return int(db.execute(f"SELECT id FROM {table} WHERE name=?", (name,)).fetchone()[0])


def _recipe_items(db: sqlite3.Connection, recipe_id: int) -> list[tuple[str, int, str]]:
    items = [("ingredient", int(row[0]), str(row[1])) for row in db.execute(
        "SELECT i.id,i.name FROM recipe_ingredients ri JOIN ingredients i ON i.id=ri.ingredient_id WHERE ri.recipe_id=?", (recipe_id,)
    )]
    items.extend(("seasoning", int(row[0]), str(row[1])) for row in db.execute(
        "SELECT s.id,s.name FROM recipe_seasonings rs JOIN seasonings s ON s.id=rs.seasoning_id WHERE rs.recipe_id=?", (recipe_id,)
    ))
    return items


def _resolve_sources(items: list[tuple[str, int, str]], raw_source: str) -> list[tuple[str, int, str]]:
    source = _canonical(raw_source)
    source = source.replace("內餡", "").strip()
    resolved = []
    for kind, item_id, item_name in items:
        name = _canonical(item_name)
        if source == name or source in name:
            resolved.append((kind, item_id, item_name))
    return list({(kind, item_id): (kind, item_id, item_name) for kind, item_id, item_name in resolved}.values())


def import_substitutions(db: sqlite3.Connection) -> tuple[int, int]:
    db.executescript("""
        CREATE TABLE IF NOT EXISTS recipe_ingredient_substitutions (
            recipe_id INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
            source_ingredient_id INTEGER NOT NULL REFERENCES ingredients(id) ON DELETE CASCADE,
            substitute_ingredient_id INTEGER NOT NULL REFERENCES ingredients(id) ON DELETE CASCADE,
            usage_note TEXT NOT NULL,
            cooking_adjustment TEXT,
            PRIMARY KEY (recipe_id, source_ingredient_id, substitute_ingredient_id),
            CHECK (source_ingredient_id <> substitute_ingredient_id)
        );
        CREATE TABLE IF NOT EXISTS recipe_seasoning_substitutions (
            recipe_id INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
            source_seasoning_id INTEGER NOT NULL REFERENCES seasonings(id) ON DELETE CASCADE,
            substitute_seasoning_id INTEGER NOT NULL REFERENCES seasonings(id) ON DELETE CASCADE,
            usage_note TEXT NOT NULL,
            cooking_adjustment TEXT,
            PRIMARY KEY (recipe_id, source_seasoning_id, substitute_seasoning_id),
            CHECK (source_seasoning_id <> substitute_seasoning_id)
        );
    """)
    items = json.loads(SOURCE.read_text(encoding="utf-8"))
    inserted_ingredients = inserted_seasonings = 0
    skipped = []
    for item in items:
        recipe_name = item["recipe_name"].replace("（烤箱）", "").replace("(烤箱)", "")
        recipe = db.execute("SELECT id FROM recipes WHERE name=?", (recipe_name,)).fetchone()
        if recipe is None:
            skipped.append(f"找不到料理：{recipe_name}")
            continue
        recipe_id = int(recipe[0])
        db.execute("DELETE FROM recipe_ingredient_substitutions WHERE recipe_id=?", (recipe_id,))
        db.execute("DELETE FROM recipe_seasoning_substitutions WHERE recipe_id=?", (recipe_id,))
        recipe_items = _recipe_items(db, recipe_id)
        for suggestion in item.get("suggestions", []):
            if "→" not in suggestion:
                continue
            raw_sources, raw_targets = (part.strip() for part in suggestion.split("→", 1))
            if "+" in raw_sources or "＋" in raw_sources:
                skipped.append(f"複合原食材未拆分：{recipe_name} / {suggestion}")
                continue
            sources = [part.strip() for part in SEPARATORS.split(raw_sources) if part.strip()]
            targets = [part.strip() for part in SEPARATORS.split(raw_targets) if part.strip()]
            for raw_source in sources:
                source_rows = _resolve_sources(recipe_items, raw_source)
                if not source_rows:
                    skipped.append(f"原食材未對應到食譜材料：{recipe_name} / {raw_source}")
                    continue
                for target in targets:
                    if "+" in target or "＋" in target:
                        skipped.append(f"複合替代未拆分：{recipe_name} / {raw_source} → {target}")
                        continue
                    canonical_target = _canonical(target)
                    for kind, source_id, _source_name in source_rows:
                        target_id = _catalog_id(db, kind, canonical_target)
                        if target_id == source_id:
                            continue
                        table, source_col, target_col = (
                            ("recipe_ingredient_substitutions", "source_ingredient_id", "substitute_ingredient_id")
                            if kind == "ingredient" else
                            ("recipe_seasoning_substitutions", "source_seasoning_id", "substitute_seasoning_id")
                        )
                        before = db.total_changes
                        db.execute(
                            f"INSERT OR IGNORE INTO {table}(recipe_id,{source_col},{target_col},usage_note) VALUES(?,?,?,?)",
                            (recipe_id, source_id, target_id, f"依《替代食材.docx》列於「{recipe_name}」的替代建議；文件未提供烹調調整說明。"),
                        )
                        if db.total_changes > before:
                            if kind == "ingredient": inserted_ingredients += 1
                            else: inserted_seasonings += 1
    if skipped:
        print(f"未直接匯入 {len(skipped)} 項需人工確認的組合：")
        for reason in skipped:
            print(f"- {reason}")
    return inserted_ingredients, inserted_seasonings


def main() -> None:
    db = sqlite3.connect(ROOT / "data" / "菜就多煉.sqlite3")
    try:
        db.execute("PRAGMA foreign_keys=ON")
        inserted_ingredients, inserted_seasonings = import_substitutions(db)
        problems = db.execute("PRAGMA foreign_key_check").fetchall()
        if problems:
            raise RuntimeError(f"Foreign key check failed: {problems[:5]}")
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    print(f"新增食材替代 {inserted_ingredients} 筆、調味料替代 {inserted_seasonings} 筆。")


if __name__ == "__main__":
    main()

