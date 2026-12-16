"""Import recipes transcribed from user-provided notes without inventing data."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from database.recipe_exclusions import remove_excluded_recipes  # noqa: E402

DB_PATH = ROOT / "data" / "菜就多煉.sqlite3"

INGREDIENTS = [
    ("chicken-thigh", "雞腿排", "肉類", []), ("lemon", "檸檬", "水果", []),
    ("chicken-wing", "雞翅", "肉類", []), ("cola", "可樂", "飲品", []),
    ("pork-belly", "豬五花", "肉類", ["五花肉"]), ("chili", "辣椒", "辛香料", []),
    ("dried-wood-ear", "乾木耳", "菇類", ["木耳"]),
    ("sea-bass", "鱸魚", "水產", ["金目鱸魚片", "鱸魚清肉"]),
    ("enoki", "鴻禧菇", "菇類", []), ("pork-shoulder", "梅花豬肉", "肉類", []),
    ("dried-radish", "菜脯", "醃漬物", ["蘿蔔乾"]),
    ("seaweed", "海苔", "海藻", []), ("flour", "麵粉", "粉類", []),
    ("dried-bean-curd", "豆干", "豆製品", []), ("vegetarian-chicken", "素雞", "豆製品", []),
    ("fried-tofu-puff", "三角油豆腐", "豆製品", []),
    ("pork-ribs", "豬肋排", "肉類", []), ("leek", "大蔥", "蔬菜", []),
    ("soft-tofu", "嫩豆腐", "豆製品", []), ("water", "水", "液體", []),
    ("onion", "洋蔥", "蔬菜", []), ("zucchini", "櫛瓜", "蔬菜", []),
]
SEASONINGS = [
    ("honey", "蜂蜜", "甜味調味"), ("black-pepper", "黑胡椒", "辛香調味"),
    ("sesame", "白芝麻", "裝飾調味"), ("rice-wine", "米酒", "酒類調味"),
    ("rock-sugar", "冰糖", "糖類"), ("thick-soy-sauce", "醬油膏", "醬料"),
    ("brown-sugar", "黑糖粉", "糖類"), ("braising-packet", "滷包", "香料"),
    ("berry-vinegar", "野櫻莓果醋／烏醋", "醋類"),
    ("teriyaki-sauce", "照燒醬", "醬料"),
    ("doenjang", "韓式大醬", "韓式調味"), ("gochujang", "韓式辣醬", "韓式調味"),
    ("sesame-oil", "香油", "油脂"), ("white-sesame-oil", "白麻油", "油脂"),
    ("msg", "味精", "基礎調味"),
]


def migrate_nullable_servings(db: sqlite3.Connection) -> None:
    sql = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='recipes'").fetchone()[0]
    columns = {row[1] for row in db.execute("PRAGMA table_info(recipes)")}
    if all(name in columns for name in ("cuisine_label", "base_servings_text", "image_path")) and "dessert" in sql and "cook_time_min INTEGER NOT NULL" not in sql:
        return
    db.execute("DROP TABLE IF EXISTS recipes_new")
    db.execute("""CREATE TABLE recipes_new (
        id INTEGER PRIMARY KEY, slug TEXT NOT NULL UNIQUE, name TEXT NOT NULL UNIQUE,
        cuisine_type TEXT NOT NULL CHECK (cuisine_type IN ('taiwanese', 'japanese', 'korean', 'western', 'chinese','dessert','other')),
        cuisine_label TEXT, description TEXT NOT NULL, cook_time_min INTEGER CHECK (cook_time_min IS NULL OR cook_time_min > 0),
        base_servings REAL CHECK (base_servings IS NULL OR base_servings > 0),
        base_servings_text TEXT, source_name TEXT, source_url TEXT, source_license TEXT, image_path TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    preserved = ["id","slug","name","cuisine_type","description","cook_time_min","base_servings","source_name","source_url","source_license","image_path","created_at"]
    available = columns
    target = ["cuisine_label" if "cuisine_label" in available else "NULL", "base_servings_text" if "base_servings_text" in available else "NULL"]
    select = [name if name in available else "NULL" for name in preserved]
    db.execute(f"INSERT INTO recipes_new(id,slug,name,cuisine_type,description,cook_time_min,base_servings,source_name,source_url,source_license,image_path,created_at,cuisine_label,base_servings_text) SELECT {','.join(select+target)} FROM recipes")
    db.execute("DROP TABLE recipes")
    db.execute("ALTER TABLE recipes_new RENAME TO recipes")
    db.execute("CREATE INDEX IF NOT EXISTS idx_recipes_cuisine_time ON recipes(cuisine_type,cook_time_min)")


def add_catalog(db: sqlite3.Connection) -> None:
    for slug, name, category, aliases in INGREDIENTS:
        db.execute("INSERT OR IGNORE INTO ingredients(slug,name,category,aliases_json) VALUES(?,?,?,?)",
                   (slug, name, category, json.dumps(aliases, ensure_ascii=False)))
    for slug, name, category in SEASONINGS:
        db.execute("INSERT OR IGNORE INTO seasonings(slug,name,category) VALUES(?,?,?)", (slug, name, category))
    db.execute("INSERT OR IGNORE INTO equipment(slug,name,category) VALUES('steamer','蒸鍋','cookware')")


def ids(db: sqlite3.Connection, table: str) -> dict[str, int]:
    return {slug: ident for ident, slug in db.execute(f"SELECT id,slug FROM {table}")}


def import_recipes(db: sqlite3.Connection) -> int:
    migrate_nullable_servings(db)
    add_catalog(db)
    ing, sea = ids(db, "ingredients"), ids(db, "seasonings")
    pan = db.execute("SELECT id FROM equipment WHERE slug='frying-pan'").fetchone()[0]
    steamer = db.execute("SELECT id FROM equipment WHERE slug='steamer'").fetchone()[0]
    recipes = [
      dict(slug="user-lemon-chicken-thigh", name="檸檬雞腿排", time=35, servings=2,
        description="依使用者提供的食譜整理。含醃漬冷藏20分鐘與煎製時間；原文醬汁步驟未列煮沸或收汁時間。",
        ingredients=[("chicken-thigh","2","piece","雞腿排"),("garlic","4","piece","蒜瓣"),("lemon","1","piece","共1顆：醃料與醬汁各半顆")],
        seasonings=[("cooking-oil","1/2","tbsp"),("white-pepper","1/3","tsp"),("salt","1/3","tsp"),("honey","1.5","tsp"),("oyster-sauce","1","tsp"),("black-pepper","1/3","tsp")], equipment=[pan],
        steps=["雞腿肉面逆紋垂直劃刀；兩面撒鹽及白胡椒，冷藏靜置20分鐘。","平底鍋小火加油潤鍋，雞腿皮面朝下，蓋鍋煎10分鐘後翻面，加入蒜片煎香。","肉面朝下，蓋鍋再煎5分鐘。","熄火，加入蜂蜜、半顆檸檬汁、蠔油、黑胡椒調成的醬汁，與鍋中油脂拌勻。"]),
      dict(slug="user-cola-chicken-wings", name="可樂雞翅", time=10, servings=2,
        description="依使用者提供的食譜整理。10分鐘是燉煮時間，煎香與收汁時間未計；白芝麻用量為適量，原文未給數字。",
        ingredients=[("chicken-wing","8","piece","1盒，約8支"),("scallion","1","piece","青蔥"),("ginger","1","piece","薑片"),("garlic","2","piece","蒜瓣")],
        seasonings=[("soy-sauce","100","ml")], equipment=[pan],
        steps=["雞翅擦乾，兩面各劃兩刀。","中火將雞翅兩面煎至金黃。","加入醬油、可樂、薑片、蒜瓣及青蔥；煮滾後轉小火蓋鍋燉10分鐘。","取出薑、蒜、蔥，轉中大火並持續翻動收汁至濃稠。","盛盤，撒適量熟白芝麻。"]),
      dict(slug="user-taiwanese-braised-pork", name="台式紅燒肉", time=90, servings=None,
        description="依使用者提供的食譜整理；份量未註明。明細寫燉煮60分鐘、總時間約90分鐘。熱水原文記600但未標單位；蒜粒為1把，兩者不作數值換算。",
        ingredients=[("pork-belly","500","g","帶皮"),("scallion","3","piece","蔥"),("ginger","4","piece","薑片"),("chili","2","piece","辣椒")],
        seasonings=[("rock-sugar","2","tbsp"),("thick-soy-sauce","1","tbsp"),("soy-sauce","80","ml"),("rice-wine","50","ml")], equipment=[pan],
        steps=["五花肉冷水下鍋，加入薑片和少許米酒；煮滾後續煮3分鐘，撈起洗淨擦乾。","五花肉以中小火煸至表面金黃、出油，盛起。","用豬油炒香蔥段、薑片、蒜粒和辣椒；撥開辛香料，加入冰糖小火炒至琥珀色。","肉回鍋裹上糖色，加入醬油與醬油膏炒香；沿鍋邊淋米酒。依原文加入熱水600（未標單位），煮滾後小火蓋鍋燉60分鐘。","開蓋轉中大火，翻動收汁至濃稠發亮。"]),
      dict(slug="user-stir-fried-cabbage", name="炒高麗菜", time=3, servings=None,
        description="依使用者提供的食譜整理；份量未註明。標示的烹調時間約3分鐘（備料及未計時翻炒未計入）。",
        ingredients=[("cabbage","0.5","piece","約半顆"),("dried-wood-ear","40","g","泡軟"),("carrot","40","g","紅蘿蔔"),("garlic","5","piece","蒜瓣"),("chili","1","piece","辣椒")],
        seasonings=[("salt","1/4","tsp"),("rice-wine","1","tbsp"),("cooking-oil","1","tbsp")], equipment=[pan],
        steps=["高麗菜切塊、泡洗後瀝乾；木耳泡軟，紅蘿蔔切片，蒜拍碎，辣椒去籽切圈。","小火以油爆香蒜頭，加入紅蘿蔔和木耳翻炒，蓋鍋蒸炒2分鐘後加鹽。","放入高麗菜，沿鍋邊加米酒，蓋鍋蒸炒1分鐘；開蓋翻炒至高麗菜呈清透，加入辣椒拌炒。"]),
      dict(slug="user-steamed-miso-sea-bass", name="清蒸味噌鱸魚", time=20, servings=None,
        description="依使用者提供的食譜整理；份量未註明。來源內容描述蒸約20分鐘，但最後蒸煮步驟細節未能讀取。青蔥末1大匙已在步驟材料說明中保留。",
        ingredients=[("sea-bass","300","g","金目鱸魚片"),("tofu","1","piece","嫩豆腐1盒"),("enoki","1","piece","鴻禧菇1包"),("water","45","ml","淨水3大匙調味噌")],
        seasonings=[("miso","1","tbsp")], equipment=[steamer],
        steps=["魚片解凍、洗淨瀝乾。","豆腐切約2公分厚片鋪盤底；味噌加淨水3大匙調開，先淋部分在豆腐上。","放上魚片並塗抹味噌醬。鴻禧菇洗淨去尾，部分放豆腐旁、其餘放魚上，再淋剩餘味噌醬。","依原食譜介紹蒸約20分鐘；原文未提供更完整的蒸煮步驟。青蔥末1大匙為原文列出的配料。"]),
      dict(slug="user-quick-braised-fish", name="十分鐘紅燒魚", time=10, servings=None,
        description="依使用者提供的食譜整理；原文份量為2–3人，資料庫不擅自選定單一份數，因此不按人數換算。另需冷藏醃1小時；標題約10分鐘未含醃漬。辣椒與青蔥在步驟出現但未列數量。",
        ingredients=[("sea-bass","300","g","鱸魚清肉"),("ginger","10","g","薑絲"),("garlic","4","piece","蒜瓣")],
        seasonings=[("salt","2","g"),("white-pepper","1","g"),("cooking-oil","1","tbsp"),("oyster-sauce","1/2","tbsp"),("berry-vinegar","1.5","tbsp"),("rice-wine","1","tbsp"),("sugar","1","tsp")], equipment=[pan],
        steps=["魚肉解凍、洗淨瀝乾，以鹽和白胡椒調味，冷藏靜置1小時。","薑切絲、蒜拍碎；調好蠔油、野櫻莓果醋或烏醋、米酒的醬汁。","小火加耐高溫食用油，魚皮朝下蓋鍋煎5分鐘。","翻面加入薑蒜再煎3分鐘。","加入醬汁和辣椒煮滾，將醬汁淋在魚身上。若使用烏醋，原文提到可加砂糖1小匙；辣椒與青蔥數量未提供。"]),
      dict(slug="user-braised-pork-lu-rou", name="滷肉", time=100, servings=None,
        description="依使用者提供的食譜整理；份量未註明。標題約60分鐘，但步驟所列35+30+35分鐘合計100分鐘，資料依步驟時間記錄。",
        ingredients=[("pork-shoulder","1200","g","梅花豬肉"),("garlic","5","piece","蒜瓣"),("ginger","4","piece","老薑片"),("water","1200","ml","水"),("dried-bean-curd","6","piece","豆干"),("vegetarian-chicken","6","piece","素雞"),("fried-tofu-puff","6","piece","三角油豆腐")],
        seasonings=[("brown-sugar","1.5","tbsp"),("cooking-oil","1","tbsp"),("oyster-sauce","2","tbsp"),("rice-wine","200","ml"),("braising-packet","50","g")], equipment=[pan],
        steps=["豬肉切大塊、汆燙並洗淨；配菜也汆燙。","炒鍋小火以油炒香薑蒜和黑糖，再放豬肉炒至微金黃。","加入米酒、滷包和水，蓋鍋中小火滷35分鐘，熄火悶30分鐘。","加入配菜，再滷35分鐘；配菜盡量浸在滷汁中。"]),
      dict(slug="user-teriyaki-tofu", name="照燒豆腐", time=15, servings=None,
        description="依使用者提供的食譜整理；份量未註明。麵粉1大匙、海苔1片、白芝麻1/3小匙及白胡椒1/4小匙均保留於步驟文字；照燒醬1/2包（50克）未換算成體積。",
        ingredients=[("tofu","1","piece","板豆腐1盒")],
        seasonings=[("teriyaki-sauce","50","g"),("cooking-oil","1","tbsp")], equipment=[pan],
        steps=["豆腐切四大塊並擦乾；海苔剪成寬條繞在豆腐上，豆腐薄薄沾麵粉。","小火加油，蓋鍋煎5分鐘後翻面，再將各側面煎上色。","加入照燒醬和白胡椒（原文1/4小匙），小火收汁，盛盤撒白芝麻（原文1/3小匙）。麵粉原文用量為1大匙。"]),
      dict(slug="user-preserved-radish-omelet", name="菜脯烘蛋", time=10, servings=None,
        description="依使用者提供的食譜整理；份量未註明。原材料表列油1/2大匙；步驟另提到蛋液可加2小匙油，此用法未列在材料表，分別保留。",
        ingredients=[("egg","5","piece","雞蛋"),("dried-radish","150","g","菜脯／蘿蔔乾"),("scallion","1","piece","青蔥")],
        seasonings=[("cooking-oil","17.5","ml")], equipment=[pan],
        steps=["菜脯切小塊，洗水換水3次後擰乾；青蔥切末，雞蛋打散。","菜脯乾鍋小火炒5分鐘，放涼後拌入蛋液和蔥花。","鍋中加油（材料表1/2大匙；步驟另提蛋液可加入2小匙油），小火倒入蛋液，用筷子劃圈；蓋鍋烘3分鐘。","熄火後用平盤協助翻面，再開小火、不加蓋烘約1.5分鐘。"]),
      dict(slug="user-doenjang-braised-pork-ribs", name="大醬燉煮排骨", cuisine="korean", time=65, servings=6,
        description="依使用者提供的食譜整理；份量為6人份。料理時間依步驟所列燉煮40分鐘、20分鐘及燜5分鐘合計，備料與前段煎炒時間未另計。白芝麻另有少量裝飾，原文未提供裝飾用量。",
        ingredients=[("pork-ribs","2","piece","豬肋排，原文記2條"),("potato","3","piece","馬鈴薯，原文記3顆"),("leek","0.5","piece","大蔥半支；切段，部分切蔥花"),("onion","1","piece","洋蔥"),("water","700","ml","水")],
        seasonings=[("doenjang","1.5","tbsp"),("gochujang","1","tsp"),("soy-sauce","1","tsp"),("sesame-oil","1","tsp"),("sugar","1","tsp"),("sesame","1","tsp")], equipment=[pan],
        steps=["先將韓式大醬、韓式辣醬、糖、醬油和1小匙白芝麻混合成醬汁。","平底鍋放入香油，炒香洋蔥。","放入豬肋排，煎至表面略上色。","加入醬料翻炒幾下，再加入700毫升水；蓋上鍋蓋燉煮約40分鐘。","加入馬鈴薯再燉約20分鐘；若鍋內水量不足，可補水，原文未註明補水量。","用筷子測試馬鈴薯，能輕易穿透即完成；加入大蔥段及蔥花，另撒少許白芝麻（裝飾用量未提供），蓋鍋燜5分鐘後盛盤。"]),
      dict(slug="user-doenjang-soup", name="大醬湯", cuisine="korean", time=10, servings=2,
        description="依使用者提供的食譜整理；份量為2人份。料理總時間未提供，時間欄記錄原文所述最長燉煮時間10分鐘，未包含炒香與備料時間。步驟提及蔥花裝飾，但食材表未列其用量。",
        ingredients=[("garlic","10","g","蒜末"),("onion","0.5","piece","洋蔥切塊"),("zucchini","0.5","piece","櫛瓜切丁"),("soft-tofu","1","piece","嫩豆腐1盒"),("egg","1","piece","雞蛋"),("water","450","ml","水")],
        seasonings=[("doenjang","25","g"),("gochujang","5","g"),("msg","3","g"),("salt","3","g"),("white-sesame-oil","3","g")], equipment=[pan],
        steps=["中小火熱鍋，使用食材表所列白麻油，依序加入蒜末、洋蔥和櫛瓜炒香。","分次加入450毫升水，煮滾後加入嫩豆腐、韓式大醬、韓式辣醬、味精和鹽。","維持滾煮5至10分鐘。","起鍋前加入蛋液；原文另提及以蔥花點綴，但食材表未列蔥花用量。"]),
    ]

    added = 0
    for recipe in recipes:
        if db.execute("SELECT 1 FROM recipes WHERE slug=?", (recipe["slug"],)).fetchone():
            continue
        cur = db.execute("""INSERT INTO recipes(slug,name,cuisine_type,description,cook_time_min,base_servings,source_name)
                          VALUES(?,?,?,?,?,?,?)""",
                         (recipe["slug"], recipe["name"], recipe.get("cuisine", "chinese"), recipe["description"], recipe["time"], recipe["servings"], "使用者提供的食譜整理（來源網址未提供）"))
        rid = cur.lastrowid
        for slug, qty, unit, note in recipe["ingredients"]:
            db.execute("INSERT INTO recipe_ingredients(recipe_id,ingredient_id,quantity_value,unit,is_required,is_primary,preparation_note) VALUES(?,?,?,?,1,0,?)",
                       (rid, ing[slug], qty, unit, note))
        # Duplicated seasonings (e.g. two listed oil amounts) are combined only when their units match.
        merged: dict[tuple[str, str], object] = {}
        for slug, qty, unit in recipe["seasonings"]:
            key = (slug, unit)
            if key in merged:
                merged[key] = str(float(merged[key]) + float(qty))
            else:
                merged[key] = qty
        for (slug, unit), qty in merged.items():
            db.execute("INSERT INTO recipe_seasonings(recipe_id,seasoning_id,quantity_value,unit) VALUES(?,?,?,?)",
                       (rid, sea[slug], qty, unit))
        db.executemany("INSERT INTO recipe_equipment(recipe_id,equipment_id,requirement_group) VALUES(?,?,?)", [(rid, eid, group) for group, eid in enumerate(recipe["equipment"], 1)])
        db.executemany("INSERT INTO recipe_steps(recipe_id,step_number,instruction) VALUES(?,?,?)",
                       [(rid, n, step) for n, step in enumerate(recipe["steps"], 1)])
        added += 1
    remove_excluded_recipes(db)
    return added


def main() -> None:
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
    print(f"新增 {added} 道食譜。" if added else "這批食譜已匯入，沒有重複新增。")


if __name__ == "__main__":
    main()
