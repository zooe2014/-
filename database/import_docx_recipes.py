"""Import the recipes transcribed from the supplied Word document."""

from __future__ import annotations

import hashlib
import json
import unicodedata
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "database" / "user_recipes_docx.json"
IMAGE_DIR = ROOT / "web" / "static" / "images" / "recipes"
DB_PATH = ROOT / "data" / "菜就多煉.sqlite3"
CUISINES = {"台式": "taiwanese", "中式": "chinese", "日式": "japanese", "韓式": "korean", "西式": "western", "甜點": "dessert", "其他": "other"}
KNOWN_SEASONINGS = {"鹽", "鹽巴", "砂糖", "糖", "糖粉", "黑糖", "醬油", "醬油膏", "蠔油", "食用油", "香油", "麻油", "橄欖油", "植物油", "沙拉油", "奶油", "黑胡椒", "白胡椒", "味噌", "韓式大醬", "韓式辣醬", "白芝麻", "米酒", "醋", "白醋", "蜂蜜", "番茄醬", "番茄糊", "美乃滋", "起司", "奶粉", "可可粉", "泡打粉", "酵母", "檸檬汁", "義式香料"}
UNITS = r"公斤|kg|KG|公克|克|g|G|毫升|ml|ML|cc|CC|公升|升|大匙|湯匙|小匙|茶匙|匙|米杯|人份|顆份|小塊|顆|個|條|片|瓣|朵|把|包|罐|杯|碗|根|尾|隻|粒|份|張|塊|盒|斤|兩|支|小撮|撮|滴|束|口"
AMOUNT = re.compile(rf"\s*(\d+(?:\.\d+)?(?:\s*/\s*\d+)?|\d+\s*[-~–—至]\s*\d+|半|一|二|兩|三|四|五|六|七|八|九|十)\s*({UNITS})?\s*$")
AMOUNT_SCAN = re.compile(rf"(\d+(?:\.\d+)?(?:\s*/\s*\d+)?|\d+\s*[-~–—至]\s*\d+|半|一|二|兩|三|四|五|六|七|八|九|十)\s*({UNITS})")
UNIT_MAP = {"公斤":"g", "kg":"g", "KG":"g", "公克":"g", "克":"g", "g":"g", "G":"g", "毫升":"ml", "ml":"ml", "ML":"ml", "cc":"ml", "CC":"ml", "公升":"ml", "升":"ml", "大匙":"tbsp", "湯匙":"tbsp", "小匙":"tsp", "茶匙":"tsp", "匙":"as_needed", "顆":"piece", "個":"piece", "條":"piece", "片":"piece", "瓣":"piece", "朵":"piece", "把":"piece", "包":"piece", "罐":"piece", "杯":"as_needed", "米杯":"as_needed", "碗":"piece", "根":"piece", "尾":"piece", "隻":"piece", "粒":"piece", "份":"piece", "人份":"as_needed", "顆份":"as_needed", "張":"piece", "塊":"piece", "小塊":"piece", "盒":"piece", "斤":"g", "兩":"piece", "支":"piece", "撮":"as_needed", "小撮":"as_needed", "滴":"piece", "束":"piece", "口":"piece"}
ALIASES = {
    "雞胸肉": "雞肉", "雞腿肉": "雞肉", "去骨雞腿肉": "雞肉", "無鹽奶油": "奶油",
    "全蛋": "雞蛋", "半熟蛋": "雞蛋", "雞蛋液": "雞蛋", "蛋液": "雞蛋",
    "熱水": "水", "冷水": "水", "溫水": "水", "冷開水": "水", "冰水": "水",
    "梅花豬肉片": "豬肉", "梅花豬肉": "豬肉", "豬五花肉片": "豬肉", "豬五花肉": "豬肉",
    "豬排骨": "豬肉", "豬肋排": "豬肉", "豬肉絲": "豬肉", "豬肉條": "豬肉",
    "豬絞肉": "豬肉", "豬肉片": "豬肉", "豬五花": "豬肉", "豬排": "豬肉",
    "牛腩或牛肋條": "牛肉", "牛肋條": "牛肉", "牛腱肉": "牛肉", "牛絞肉": "牛肉",
    "牛肉片": "牛肉", "牛排": "牛肉", "牛腩": "牛肉",
    "雞翅": "雞肉", "雞腿塊": "雞肉",
}
HEADINGS = {"醃料", "醬汁", "煲仔飯醬汁", "塔皮", "檸檬餡", "糖水", "焦糖", "餅乾底", "乳酪餡", "糖霜", "餅殼", "巧克力內餡", "外皮", "內餡", "餡料", "配料", "沾醬"}
DROP_ITEM = {"吋模具", "6吋模具", "醬汁", "煲仔飯醬汁"}


def _slug(prefix: str, name: str) -> str:
    digest = hashlib.sha1(name.encode("utf-8")).hexdigest()[:10]
    return f"docx-{prefix}-{digest}"


def _ensure_schema(db: sqlite3.Connection) -> None:
    """Upgrade older local DB tables while preserving IDs and child rows."""
    recipe_sql = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='recipes'").fetchone()[0]
    if "dessert" not in recipe_sql or "base_servings_text" not in recipe_sql:
        db.execute("DROP TABLE IF EXISTS recipes_new")
        old = {r[1] for r in db.execute("PRAGMA table_info(recipes)")}
        db.execute("""CREATE TABLE recipes_new (
            id INTEGER PRIMARY KEY, slug TEXT NOT NULL UNIQUE, name TEXT NOT NULL UNIQUE,
            cuisine_type TEXT NOT NULL CHECK(cuisine_type IN ('taiwanese','japanese','korean','western','chinese','dessert','other')),
            cuisine_label TEXT, description TEXT NOT NULL, cook_time_min INTEGER CHECK(cook_time_min IS NULL OR cook_time_min>0),
            base_servings REAL CHECK(base_servings IS NULL OR base_servings>0), base_servings_text TEXT,
            source_name TEXT, source_url TEXT, source_license TEXT, image_path TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
        columns = ["id","slug","name","cuisine_type","description","cook_time_min","base_servings","source_name","source_url","source_license","image_path","created_at"]
        select = [c if c in old else ("NULL AS " + c) for c in columns]
        select += ["NULL AS cuisine_label", "NULL AS base_servings_text"]
        db.execute(f"INSERT INTO recipes_new ({','.join(columns+['cuisine_label','base_servings_text'])}) SELECT {','.join(select)} FROM recipes")
        db.execute("DROP TABLE recipes")
        db.execute("ALTER TABLE recipes_new RENAME TO recipes")
    for table, ref in (("recipe_ingredients", "ingredient_id"), ("recipe_seasonings", "seasoning_id")):
        cols = {r[1] for r in db.execute(f"PRAGMA table_info({table})")}
        if "quantity_text" not in cols or "as_needed" not in db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()[0]:
            db.execute(f"DROP TABLE IF EXISTS {table}_new")
            item_table = "ingredients" if table == "recipe_ingredients" else "seasonings"
            extra = ", is_primary INTEGER NOT NULL DEFAULT 0 CHECK(is_primary IN (0,1)), preparation_note TEXT" if table == "recipe_ingredients" else ", taste_adjustable INTEGER NOT NULL DEFAULT 1 CHECK(taste_adjustable IN (0,1))"
            flags = "is_required, is_primary, preparation_note" if table == "recipe_ingredients" else "is_required, taste_adjustable"
            defaults = "is_required, is_primary, preparation_note" if table == "recipe_ingredients" else "is_required, taste_adjustable"
            default_select = "is_required, is_primary, preparation_note" if table == "recipe_ingredients" else "is_required, taste_adjustable"
            unit_check = "'g','ml','piece','as_needed'" if table == "recipe_ingredients" else "'g','ml','tsp','tbsp','as_needed'"
            db.execute(f"CREATE TABLE {table}_new (recipe_id INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE, {ref} INTEGER NOT NULL REFERENCES {item_table}(id), quantity_value TEXT CHECK(quantity_value IS NULL OR CAST(quantity_value AS REAL)>0), quantity_text TEXT, unit TEXT NOT NULL CHECK(unit IN ({unit_check})), {default_select}, PRIMARY KEY(recipe_id,{ref}))")
            sel = f"recipe_id,{ref},quantity_value,NULL,unit,{flags}"
            db.execute(f"INSERT INTO {table}_new SELECT {sel} FROM {table}")
            db.execute(f"DROP TABLE {table}")
            db.execute(f"ALTER TABLE {table}_new RENAME TO {table}")
    db.execute("CREATE INDEX IF NOT EXISTS idx_recipes_cuisine_time ON recipes(cuisine_type,cook_time_min)")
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


def _catalog(db: sqlite3.Connection, item: str, seasoning: bool) -> int:
    table = "seasonings" if seasoning else "ingredients"
    row = db.execute(f"SELECT id FROM {table} WHERE name=?", (item,)).fetchone()
    if row:
        return int(row[0])
    if not seasoning:
        for ident, aliases in db.execute("SELECT id,aliases_json FROM ingredients"):
            try:
                if item in json.loads(aliases):
                    return int(ident)
            except (TypeError, json.JSONDecodeError):
                continue
    slug = _slug("s" if seasoning else "i", item)
    suffix = 1
    while db.execute(f"SELECT 1 FROM {table} WHERE slug=?", (slug,)).fetchone():
        slug = f"{_slug('s' if seasoning else 'i', item)}-{suffix}"
        suffix += 1
    category = "食譜調味" if seasoning else "食譜食材"
    if seasoning:
        db.execute("INSERT OR IGNORE INTO seasonings(slug,name,category) VALUES(?,?,?)", (slug,item,category))
    else:
        db.execute("INSERT OR IGNORE INTO ingredients(slug,name,category) VALUES(?,?,?)", (slug,item,category))
    row = db.execute(f"SELECT id FROM {table} WHERE name=?", (item,)).fetchone()
    if row is None:
        raise RuntimeError(f"Unable to add catalog item {item!r} to {table}")
    return int(row[0])


def _clean_name(value: str) -> str:
    name = unicodedata.normalize("NFKC", value).strip()
    name = re.sub(r"\([^)]*\)|（[^）]*）", "", name)
    name = re.split(r"[（(]", name, maxsplit=1)[0]
    name = re.sub(r"\s+", " ", name).strip(" ：:，,、%（）() ")
    name = ALIASES.get(name, name)
    for alias, canonical in ALIASES.items():
        name = name.replace(alias, canonical)
    for base in ("雞肉", "牛肉", "豬肉"):
        name = re.sub(rf"(?:{base}(?:或{base})+)", base, name)
    return name


def _equipment_options(lines: list[str]) -> list[tuple[int, str]]:
    """Return required equipment groups; only explicit OR choices share a group."""
    result: list[tuple[int, str]] = []
    group_id = 0
    for line in lines:
        for requirement in re.split(r"[、，,]+", line):
            options = [name.strip() for name in re.split(r"或|／|/", requirement) if name.strip()]
            if not options:
                continue
            group_id += 1
            result.extend((group_id, name) for name in options)
    return result


def _segments(line: str) -> list[str]:
    clean = unicodedata.normalize("NFKC", line).strip()
    clean = re.sub(r"^[\s•·\-]+", "", clean)
    if ":" in clean or "：" in clean:
        head, tail = re.split(r"[:：]", clean, maxsplit=1)
        if head.strip() in HEADINGS:
            clean = tail.strip()
        elif not tail.strip():
            return []
    for heading in ("巧克力口味)", "紅茶口味)"):
        clean = clean.replace(heading, "")
    if not clean or clean.strip(" ：:%") in HEADINGS | DROP_ITEM:
        return []
    if re.fullmatch(r"\d*\s*吋模具\s*\d*", clean):
        return []
    parts = [part.strip(" ：:%") for part in re.split(r"[、，,;；%]+", clean) if part.strip(" ：:%")]
    result: list[str] = []
    for part in parts:
        compact = re.sub(r"\s+", "", part)
        if "黑巧克力雞蛋液適量" in compact:
            result.extend(["黑巧克力 適量", "雞蛋液 適量"])
            continue
        # Split a source paragraph containing several independently measured items.
        part_for_scan = re.sub(r"\([^)]*\)|（[^）]*）", "", part)
        tokens = list(AMOUNT_SCAN.finditer(part_for_scan))
        if len(tokens) > 1:
            cursor = 0
            pieces = []
            for token in tokens:
                item_name = part_for_scan[cursor:token.start()].strip()
                if item_name:
                    pieces.append(f"{item_name} {token.group(0)}")
                cursor = token.end()
            tail = part_for_scan[cursor:].strip()
            if tail and not any(char.isdigit() for char in tail):
                pieces.append(tail)
            result.extend(pieces)
        else:
            result.append(part)
    return result


def _amount(line: str) -> tuple[str, str, str | None, str]:
    line = unicodedata.normalize("NFKC", line)
    clean = re.sub(r"^[\s•·\-]+", "", line).strip()
    notes = re.findall(r"\([^)]*\)|（[^）]*）", clean)
    measurable = re.sub(r"\([^)]*\)|（[^）]*）", "", clean).strip()
    measurable = re.sub(r"[（(][^）)]*$", "", measurable).strip()
    qualitative = re.search(r"(均勻份量|適量|少許|少量|酌量|依個人口味|依喜好)\s*$", measurable)
    if qualitative:
        name = _clean_name(measurable[:qualitative.start()])
        qtext = qualitative.group(1) + ("".join(notes) if notes else "")
        return name, "as_needed", None, qtext
    match = AMOUNT.search(measurable)
    if not match:
        incomplete = re.search(r"(\d+(?:\.\d+)?\s*[~\-–—至]\s*)$", measurable)
        if incomplete:
            name = _clean_name(measurable[:incomplete.start()])
            return name, "as_needed", None, incomplete.group(1).strip() + ("".join(notes) if notes else "")
        name = _clean_name(measurable)
        return name, "as_needed", None, "原文未標示用量"
    name = _clean_name(measurable[:match.start()])
    raw, unit_text = match.group(1), match.group(2) or ""
    unit = UNIT_MAP.get(unit_text, "as_needed")
    numeric = raw.replace(" ", "")
    chinese_numbers = {"半":"0.5", "一":"1", "二":"2", "兩":"2", "三":"3", "四":"4", "五":"5", "六":"6", "七":"7", "八":"8", "九":"9", "十":"10"}
    if numeric in chinese_numbers:
        numeric = chinese_numbers[numeric]
    if any(symbol in numeric for symbol in ("-","~","–","—","至")):
        value = None
    elif "/" in numeric:
        a,b=numeric.split("/",1)
        value = str(float(a)/float(b))
    else:
        value = numeric
    if unit == "g" and unit_text == "公斤" and value is not None: value = str(float(value)*1000)
    if unit == "g" and unit_text == "斤" and value is not None: value = str(float(value)*600)
    if unit == "g" and unit_text == "兩" and value is not None: value = str(float(value)*37.5)
    if unit == "as_needed": value = None
    amount_text = (raw + (unit_text or "")).replace(" ", "") + ("".join(notes) if notes else "")
    return name, unit, value, amount_text


def _merge_ingredient(db: sqlite3.Connection, alias_name: str, canonical_name: str) -> None:
    alias = db.execute("SELECT id FROM ingredients WHERE name=?", (alias_name,)).fetchone()
    canonical = db.execute("SELECT id,aliases_json FROM ingredients WHERE name=?", (canonical_name,)).fetchone()
    if alias is None or alias_name == canonical_name:
        return
    if canonical is None:
        db.execute("UPDATE ingredients SET name=? WHERE id=?", (canonical_name, alias[0]))
        return
    old_id, new_id = int(alias[0]), int(canonical[0])
    for row in db.execute("SELECT recipe_id,quantity_value,quantity_text,unit,is_required,is_primary,preparation_note FROM recipe_ingredients WHERE ingredient_id=?", (old_id,)).fetchall():
        existing = db.execute("SELECT quantity_value,quantity_text,unit,is_required,is_primary,preparation_note FROM recipe_ingredients WHERE recipe_id=? AND ingredient_id=?", (row[0],new_id)).fetchone()
        if existing:
            texts = [r[0] or (f"{r[1]} {r[2]}" if r[1] is not None else "") for r in (existing,row)]
            text_value = "；".join(dict.fromkeys(t for t in texts if t)) or None
            notes = "；".join(dict.fromkeys(t for t in (existing[5],row[6]) if t)) or None
            db.execute("UPDATE recipe_ingredients SET quantity_value=NULL,quantity_text=?,unit='as_needed',is_required=?,is_primary=?,preparation_note=? WHERE recipe_id=? AND ingredient_id=?", (text_value,max(existing[3],row[4]),max(existing[4],row[5]),notes,row[0],new_id))
            db.execute("DELETE FROM recipe_ingredients WHERE recipe_id=? AND ingredient_id=?", (row[0],old_id))
        else:
            db.execute("UPDATE recipe_ingredients SET ingredient_id=? WHERE recipe_id=? AND ingredient_id=?", (new_id,row[0],old_id))
    for search_id, in db.execute("SELECT search_request_id FROM search_request_ingredients WHERE ingredient_id=?",(old_id,)).fetchall():
        if db.execute("SELECT 1 FROM search_request_ingredients WHERE search_request_id=? AND ingredient_id=?",(search_id,new_id)).fetchone():
            db.execute("DELETE FROM search_request_ingredients WHERE search_request_id=? AND ingredient_id=?",(search_id,old_id))
        else:
            db.execute("UPDATE search_request_ingredients SET ingredient_id=? WHERE search_request_id=? AND ingredient_id=?",(new_id,search_id,old_id))
    for source_id, substitute_id, usage, adjustment in db.execute("SELECT source_ingredient_id,substitute_ingredient_id,usage_note,cooking_adjustment FROM ingredient_substitutions WHERE source_ingredient_id=? OR substitute_ingredient_id=?",(old_id,old_id)).fetchall():
        new_source = new_id if source_id == old_id else source_id
        new_substitute = new_id if substitute_id == old_id else substitute_id
        db.execute("DELETE FROM ingredient_substitutions WHERE source_ingredient_id=? AND substitute_ingredient_id=?",(source_id,substitute_id))
        if new_source != new_substitute:
            db.execute("INSERT OR IGNORE INTO ingredient_substitutions(source_ingredient_id,substitute_ingredient_id,usage_note,cooking_adjustment) VALUES(?,?,?,?)",(new_source,new_substitute,usage,adjustment))
    try:
        aliases = json.loads(canonical[1])
    except (TypeError,json.JSONDecodeError):
        aliases = []
    if alias_name not in aliases:
        aliases.append(alias_name)
        db.execute("UPDATE ingredients SET aliases_json=? WHERE id=?",(json.dumps(aliases,ensure_ascii=False),new_id))
    db.execute("DELETE FROM ingredients WHERE id=?",(old_id,))


def _merge_named_aliases(db: sqlite3.Connection) -> None:
    for old, new in ALIASES.items():
        _merge_ingredient(db, old, new)


def _prune_unused_docx_ingredients(db: sqlite3.Connection) -> None:
    db.execute("""DELETE FROM ingredients WHERE slug LIKE 'docx-i-%'
        AND NOT EXISTS (SELECT 1 FROM recipe_ingredients ri WHERE ri.ingredient_id=ingredients.id)
        AND NOT EXISTS (SELECT 1 FROM search_request_ingredients sri WHERE sri.ingredient_id=ingredients.id)
        AND NOT EXISTS (SELECT 1 FROM ingredient_substitutions s WHERE s.source_ingredient_id=ingredients.id OR s.substitute_ingredient_id=ingredients.id)
        AND NOT EXISTS (SELECT 1 FROM recipe_ingredient_substitutions s WHERE s.source_ingredient_id=ingredients.id OR s.substitute_ingredient_id=ingredients.id)""")


def _save_ingredient(db: sqlite3.Connection, recipe_id: int, ingredient_id: int, value: str | None, text_value: str, unit: str) -> None:
    old = db.execute("SELECT quantity_value,quantity_text,unit,preparation_note FROM recipe_ingredients WHERE recipe_id=? AND ingredient_id=?",(recipe_id,ingredient_id)).fetchone()
    is_required = 0 if "可省略" in text_value else 1
    if old is None:
        db.execute("INSERT INTO recipe_ingredients(recipe_id,ingredient_id,quantity_value,quantity_text,unit,is_required,is_primary) VALUES(?,?,?,?,?,?,0)",(recipe_id,ingredient_id,value,text_value,unit if unit in {"g","ml","piece"} else "as_needed",is_required))
        return
    prior = old[1] or (f"{old[0]} {old[2]}" if old[0] is not None else "")
    combined = "；".join(dict.fromkeys(x for x in (prior,text_value) if x))
    db.execute("UPDATE recipe_ingredients SET quantity_value=NULL,quantity_text=?,unit='as_needed',is_required=MAX(COALESCE(is_required,1),?) WHERE recipe_id=? AND ingredient_id=?",(combined,is_required,recipe_id,ingredient_id))


def _save_seasoning(db: sqlite3.Connection, recipe_id: int, seasoning_id: int, value: str | None, text_value: str, unit: str) -> None:
    old = db.execute("SELECT quantity_value,quantity_text,unit FROM recipe_seasonings WHERE recipe_id=? AND seasoning_id=?",(recipe_id,seasoning_id)).fetchone()
    if old is None:
        db.execute("INSERT INTO recipe_seasonings(recipe_id,seasoning_id,quantity_value,quantity_text,unit) VALUES(?,?,?,?,?)",(recipe_id,seasoning_id,value,text_value,unit))
        return
    prior = old[1] or (f"{old[0]} {old[2]}" if old[0] is not None else "")
    combined = "；".join(dict.fromkeys(x for x in (prior,text_value) if x))
    db.execute("UPDATE recipe_seasonings SET quantity_value=NULL,quantity_text=?,unit='as_needed' WHERE recipe_id=? AND seasoning_id=?",(combined,recipe_id,seasoning_id))


def _servings(text: str) -> int | float | None:
    # Preserve source text separately. A range of people-servings uses its
    # midpoint as an explicitly approximate scaling basis; unit yields are not
    # interpreted as people-servings.
    m = re.fullmatch(
        r"\s*(?:約|大約|約為|大約為)?\s*(\d+)"
        r"(?:\s*[～~〜–—-]\s*(\d+))?\s*(?:人\s*份|人|份)"
        r"(?:\s*[（(][^）)]*[）)])?\s*",
        text,
    )
    if not m:
        return None
    low = int(m.group(1))
    high = int(m.group(2)) if m.group(2) else low
    return (low + high) / 2 if high != low else low


def import_recipes(db: sqlite3.Connection) -> int:
    _ensure_schema(db)
    recipes = json.loads(SOURCE.read_text(encoding="utf-8"))
    known_equipment = {row[1]: row[0] for row in db.execute("SELECT id,name FROM equipment")}
    imported = 0
    for item in recipes:
        slug = "docx-" + hashlib.sha1(item["name"].encode("utf-8")).hexdigest()[:16]
        existing = db.execute("SELECT id FROM recipes WHERE slug=?", (slug,)).fetchone()
        if existing is None and db.execute("SELECT 1 FROM recipes WHERE name=?", (item["name"],)).fetchone():
            continue
        cuisine_text = item["cuisine_text"].split("、")[0]
        cuisine = CUISINES.get(cuisine_text, "other")
        servings_text = item["servings_text"].strip()
        servings = _servings(servings_text)
        image_file = item.get("image_file")
        image_path = f"/images/recipes/{image_file}" if image_file and (IMAGE_DIR / image_file).is_file() else None
        description = "依使用者提供的《食譜.docx》整理；原文未附來源網址。"
        if existing:
            rid = int(existing[0])
            for table in ("recipe_ingredients","recipe_seasonings","recipe_equipment","recipe_steps"):
                db.execute(f"DELETE FROM {table} WHERE recipe_id=?",(rid,))
            db.execute("UPDATE recipes SET cuisine_type=?,cuisine_label=?,description=?,cook_time_min=?,base_servings=?,base_servings_text=?,source_name=?,image_path=? WHERE id=?",(cuisine,item["cuisine_text"],description,item.get("cook_time_min"),servings,servings_text,"使用者提供的《食譜.docx》",image_path,rid))
        else:
            cur = db.execute("""INSERT INTO recipes(slug,name,cuisine_type,cuisine_label,description,cook_time_min,base_servings,base_servings_text,source_name,image_path)
                VALUES(?,?,?,?,?,?,?,?,?,?)""", (slug,item["name"],cuisine,item["cuisine_text"],description,item.get("cook_time_min"),servings,servings_text,"使用者提供的《食譜.docx》",image_path))
            rid = int(cur.lastrowid)
        for section, is_seasoning in ((item.get("ingredient_lines",[]),False),(item.get("seasoning_lines",[]),True)):
            for line in section:
                for segment in _segments(line):
                    name,unit,value,quantity_text = _amount(segment)
                    item_name = _clean_name(name)
                    if not item_name or item_name in DROP_ITEM or item_name in HEADINGS:
                        continue
                    seasoning = is_seasoning or item_name in KNOWN_SEASONINGS
                    item_unit, item_value = unit, value
                    if seasoning and item_unit == "piece":
                        item_unit, item_value = "as_needed", None
                    iid = _catalog(db,item_name,seasoning)
                    if seasoning:
                        _save_seasoning(db,rid,iid,item_value,quantity_text,item_unit)
                    else:
                        _save_ingredient(db,rid,iid,item_value,quantity_text,item_unit)
        for requirement_group, name in _equipment_options(item.get("equipment_lines", [])):
            eid=known_equipment.get(name)
            if eid is None:
                db.execute("INSERT OR IGNORE INTO equipment(slug,name,category) VALUES(?,?,?)",(_slug("e",name),name,"appliance" if any(x in name for x in ("烤箱","氣炸鍋","電鍋","微波爐")) else "cookware"))
                eid=int(db.execute("SELECT id FROM equipment WHERE name=?",(name,)).fetchone()[0]); known_equipment[name]=eid
            db.execute("INSERT OR IGNORE INTO recipe_equipment(recipe_id,equipment_id,requirement_group) VALUES(?,?,?)",(rid,eid,requirement_group))
        for n, step in enumerate(item["steps"],1):
            db.execute("INSERT INTO recipe_steps(recipe_id,step_number,instruction) VALUES(?,?,?)",(rid,n,step))
        imported += 1
    _merge_named_aliases(db)
    _prune_unused_docx_ingredients(db)
    return imported


def main() -> None:
    db = sqlite3.connect(DB_PATH)
    try:
        db.execute("PRAGMA foreign_keys=OFF")
        added = import_recipes(db)
        db.execute("PRAGMA foreign_keys=ON")
        issues = db.execute("PRAGMA foreign_key_check").fetchall()
        if issues:
            raise RuntimeError(f"Foreign key check failed: {issues[:5]}")
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    print(f"新增 {added} 道食譜。" if added else "這批食譜已匯入，沒有重複新增。")


if __name__ == "__main__":
    main()
