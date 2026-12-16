"""Small standard-library HTTP server for the recipe UI and RecipeMatcher API."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from uuid import uuid4
from http.cookies import CookieError, SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STATIC_ROOT = Path(__file__).with_name("static")
DATABASE_PATH = PROJECT_ROOT / "data" / "菜就多煉.sqlite3"
AUTH_DATABASE_PATH = PROJECT_ROOT / "data" / "auth.sqlite3"
SESSION_COOKIE = "recipe_session"
SESSION_TTL_SECONDS = 7 * 24 * 60 * 60
CLOUD_DATABASE_URL = os.environ.get("SUPABASE_DATABASE_URL", "").strip()
sys.path.insert(0, str(PROJECT_ROOT))

from web.auth import hash_password, hash_session_token, new_session_token, normalize_username, validate_password, verify_password  # noqa: E402
from web.cloud_store import CloudStore  # noqa: E402
from database.recipe_matcher import RecipeMatcher  # noqa: E402

CLOUD_STORE = CloudStore(CLOUD_DATABASE_URL) if CLOUD_DATABASE_URL else None


def connect_db() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    columns = {row["name"] for row in connection.execute("PRAGMA table_info(recipes)")}
    if "image_path" not in columns:
        connection.execute("ALTER TABLE recipes ADD COLUMN image_path TEXT")
    return connection


def scaled_ingredient_quantity(
    quantity: object, quantity_text: object, base_servings: object, requested_servings: object
) -> tuple[str | None, str | None]:
    """Scale numeric amounts and source-style numeric text without changing originals."""
    if base_servings is None or requested_servings is None:
        return None, None
    try:
        raw_text = str(quantity_text).strip() if quantity_text is not None else ""
        number = r"(?:\d+\s*/\s*\d+|\d+(?:\.\d+)?)"
        range_match = re.match(
            rf"^\s*({number})\s*(~|～|〜|–|—|-|至|到)\s*({number})\s*(.*?)\s*$",
            raw_text,
        )
        factor = Decimal(str(requested_servings)) / Decimal(str(base_servings))

        def parse_amount(value: str) -> Decimal:
            if "/" in value:
                numerator, denominator = value.split("/", 1)
                return Decimal(numerator.strip()) / Decimal(denominator.strip())
            return Decimal(value)

        def format_amount(value: Decimal) -> str:
            return format(value.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP).normalize(), "f")

        if range_match:
            low = format_amount(parse_amount(range_match.group(1)) * factor)
            high = format_amount(parse_amount(range_match.group(3)) * factor)
            return None, f"{low}{range_match.group(2)}{high}{range_match.group(4)}"

        match = re.match(rf"^\s*({number})\s*(.*?)\s*$", raw_text)
        if match and re.match(r"\s*(?:~|～|〜|–|—|-|至|到)", match.group(2)):
            return None, None
        raw = match.group(1) if match else str(quantity).strip() if quantity is not None else ""
        if not raw:
            return None, None
        formatted = format_amount(parse_amount(raw) * factor)
        return formatted, f"{formatted}{match.group(2)}" if match else None
    except (InvalidOperation, ValueError, ZeroDivisionError):
        return None, None


def connect_auth_db() -> sqlite3.Connection:
    connection = sqlite3.connect(AUTH_DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def require_user(connection: sqlite3.Connection, user_id: str) -> None:
    if CLOUD_STORE is not None:
        # Cloud API handlers call this only after validating the signed session
        # token against recipe_sessions; the session row already has an account FK.
        return
    if connection.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone() is None:
        raise ValueError(f"找不到使用者：{user_id}")


def ensure_auth_schema() -> None:
    """Create account tables in the configured cloud database or local SQLite file."""
    if CLOUD_STORE is not None:
        CLOUD_STORE.ensure_schema()
        return
    AUTH_DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect_auth_db() as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS accounts (
            user_id TEXT PRIMARY KEY,
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            password_salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        connection.execute("""CREATE TABLE IF NOT EXISTS login_sessions (
            token_hash TEXT PRIMARY KEY,
            user_id TEXT NOT NULL REFERENCES accounts(user_id) ON DELETE CASCADE,
            expires_at INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_login_sessions_expiry ON login_sessions(expires_at)")


def matcher_user_options(user_id: str) -> tuple[dict[str, object], int | None]:
    if CLOUD_STORE is None:
        return {"user_id": user_id}, None
    profile = CLOUD_STORE.get_profile(user_id)
    return matcher_options_from_profile(profile)


def matcher_options_from_profile(profile: dict[str, object]) -> tuple[dict[str, object], int | None]:
    settings = profile["settings"]
    return {
        "user_id": None,
        "available_equipment_ids": profile["equipment_ids"],
        "taste_level": settings["taste_level"],
        "eats_spicy": settings["eats_spicy"],
    }, int(settings["default_servings"])


class RecipeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_ROOT), **kwargs)

    def log_message(self, format: str, *args) -> None:
        # Keep the local development terminal quiet except for API errors.
        if args and str(args[1]).startswith("5"):
            super().log_message(format, *args)

    def end_headers(self) -> None:
        parsed = urlsplit(self.path)
        if parsed.path in {"/app.js", "/styles.css"} and parse_qs(parsed.query).get("v"):
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        elif parsed.path.startswith("/images/recipes/"):
            self.send_header("Cache-Control", "public, max-age=604800")
        super().end_headers()

    def send_index(self) -> None:
        page = (STATIC_ROOT / "index.html").read_bytes()
        version = hashlib.sha256(
            (STATIC_ROOT / "styles.css").read_bytes() + b"\0" + (STATIC_ROOT / "app.js").read_bytes()
        ).hexdigest()[:12]
        page = page.replace(b"__ASSET_VERSION__", version.encode("ascii"))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(page)

    def send_json(self, payload: object, status: int = 200, headers: dict[str, str] | None = None) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def read_json(self) -> dict[str, object]:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 1_000_000:
            raise ValueError("請求內容過大")
        raw = self.rfile.read(length)
        body = json.loads(raw.decode("utf-8") or "{}")
        if not isinstance(body, dict):
            raise ValueError("請求內容格式錯誤")
        return body

    def authenticated_user_id(self) -> str | None:
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            token = cookie[SESSION_COOKIE].value
        except (CookieError, KeyError, TypeError):
            return None
        if not token or len(token) > 128:
            return None
        if CLOUD_STORE is not None:
            return CLOUD_STORE.session_user_id(token)
        with connect_auth_db() as connection:
            connection.execute("DELETE FROM login_sessions WHERE expires_at <= ?", (int(time.time()),))
            row = connection.execute(
                "SELECT user_id FROM login_sessions WHERE token_hash=? AND expires_at>?",
                (hash_session_token(token), int(time.time())),
            ).fetchone()
        return str(row[0]) if row else None

    def get_session(self) -> None:
        user_id = self.authenticated_user_id()
        if user_id is None:
            self.send_json({"authenticated": False})
            return
        if CLOUD_STORE is not None:
            row = CLOUD_STORE.get_account_by_id(user_id)
        else:
            with connect_auth_db() as connection:
                row = connection.execute("SELECT user_id, username FROM accounts WHERE user_id=?", (user_id,)).fetchone()
        if row is None:
            self.send_json({"authenticated": False})
            return
        self.send_json({"authenticated": True, "user": {"id": row["user_id"], "username": row["username"]}})

    def start_session(self, user_id: str, username: str) -> None:
        token = new_session_token()
        now = int(time.time())
        if CLOUD_STORE is not None:
            CLOUD_STORE.start_session(token, user_id, now + SESSION_TTL_SECONDS)
        else:
            with connect_auth_db() as connection:
                connection.execute("DELETE FROM login_sessions WHERE expires_at <= ?", (now,))
                connection.execute(
                    "INSERT INTO login_sessions(token_hash,user_id,expires_at) VALUES(?,?,?)",
                    (hash_session_token(token), user_id, now + SESSION_TTL_SECONDS),
                )
        secure = "; Secure" if self.headers.get("X-Forwarded-Proto", "").lower() == "https" else ""
        cookie = f"{SESSION_COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={SESSION_TTL_SECONDS}{secure}"
        self.send_json(
            {"authenticated": True, "user": {"id": user_id, "username": username}},
            headers={"Set-Cookie": cookie},
        )

    def post_auth(self, body: dict[str, object], *, register: bool) -> None:
        username = normalize_username(body.get("username"))
        raw_password = body.get("password")
        if register:
            password = validate_password(raw_password)
        else:
            if not isinstance(raw_password, str) or not raw_password or len(raw_password) > 128:
                raise ValueError("帳號或密碼不正確")
            password = raw_password

        if CLOUD_STORE is not None:
            if register:
                if CLOUD_STORE.account_exists(username):
                    raise ValueError("這個帳號已被使用")
                salt, password_hash = hash_password(password)
                with connect_db() as connection:
                    default_equipment = [
                        int(row[0])
                        for row in connection.execute(
                            "SELECT equipment_id FROM user_equipment WHERE user_id='demo-user'"
                        )
                    ]
                user_id = str(uuid4())
                CLOUD_STORE.create_account(user_id, username, salt, password_hash, default_equipment)
            else:
                row = CLOUD_STORE.get_account(username)
                if row is None or not verify_password(password, row["password_salt"], row["password_hash"]):
                    raise ValueError("帳號或密碼不正確")
                user_id = str(row["user_id"])
            self.start_session(user_id, username)
            return

        if register:
            salt, password_hash = hash_password(password)
            with connect_auth_db() as connection:
                if connection.execute("SELECT 1 FROM accounts WHERE username=?", (username,)).fetchone():
                    raise ValueError("這個帳號已被使用")
                has_registered_accounts = connection.execute("SELECT 1 FROM accounts LIMIT 1").fetchone() is not None
            if has_registered_accounts:
                user_id = str(uuid4())
            else:
                with connect_db() as connection:
                    legacy_profile = connection.execute("SELECT id FROM users WHERE id='demo-user'").fetchone()
                user_id = str(legacy_profile[0]) if legacy_profile else str(uuid4())
            account_inserted = False
            try:
                with connect_auth_db() as connection:
                    connection.execute(
                        "INSERT INTO accounts(user_id,username,password_salt,password_hash) VALUES(?,?,?,?)",
                        (user_id, username, salt, password_hash),
                    )
                account_inserted = True
                with connect_db() as connection:
                    connection.execute(
                        "INSERT OR IGNORE INTO users(id,display_name) VALUES(?,?)", (user_id, "食譜使用者")
                    )
            except sqlite3.IntegrityError:
                if account_inserted:
                    with connect_auth_db() as connection:
                        connection.execute("DELETE FROM accounts WHERE user_id=?", (user_id,))
                raise ValueError("這個帳號已被使用") from None
        else:
            with connect_auth_db() as connection:
                row = connection.execute(
                    "SELECT user_id,password_salt,password_hash FROM accounts WHERE username=? COLLATE NOCASE",
                    (username,),
                ).fetchone()
            if row is None or not verify_password(password, row["password_salt"], row["password_hash"]):
                raise ValueError("帳號或密碼不正確")
            user_id = str(row["user_id"])
            with connect_db() as connection:
                if connection.execute("SELECT 1 FROM users WHERE id=?", (user_id,)).fetchone() is None:
                    raise ValueError("這個帳號已被使用")
        self.start_session(user_id, username)

    def logout(self) -> None:
        user_id = self.authenticated_user_id()
        if user_id is not None:
            cookie = SimpleCookie()
            cookie.load(self.headers.get("Cookie", ""))
            token = cookie[SESSION_COOKIE].value
            if CLOUD_STORE is not None:
                CLOUD_STORE.delete_session(token)
            else:
                with connect_auth_db() as connection:
                    connection.execute("DELETE FROM login_sessions WHERE token_hash=?", (hash_session_token(token),))
        secure = "; Secure" if self.headers.get("X-Forwarded-Proto", "").lower() == "https" else ""
        clear_cookie = f"{SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0{secure}"
        self.send_json({"logged_out": True}, headers={"Set-Cookie": clear_cookie})

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        path = unquote(parsed.path)
        query = parse_qs(parsed.query)
        if path in {"/", "/index.html"}:
            self.send_index()
            return
        if path == "/api/session":
            self.get_session()
            return
        if not path.startswith("/api/"):
            super().do_GET()
            return
        user_id = self.authenticated_user_id()
        if user_id is None:
            self.send_json({"error": "請先登入"}, 401)
        elif path == "/api/bootstrap":
            self.get_bootstrap(user_id)
        elif path == "/api/library":
            self.get_library(user_id)
        elif path == "/api/favorites":
            self.get_favorites(user_id, query.get("folder_id", [None])[0])
        elif path == "/api/folders":
            self.get_folders(user_id)
        else:
            self.send_json({"error": "找不到這個 API"}, 404)

    def do_POST(self) -> None:
        path = unquote(urlsplit(self.path).path)
        try:
            if path == "/api/logout":
                self.logout()
                return
            body = self.read_json()
            if path in {"/api/login", "/api/register"}:
                self.post_auth(body, register=path == "/api/register")
            elif (user_id := self.authenticated_user_id()) is None:
                self.send_json({"error": "請先登入"}, 401)
            elif path == "/api/match":
                self.post_match(body, user_id)
            elif path == "/api/recipe-detail":
                self.post_recipe_detail(body, user_id)
            elif path == "/api/favorites":
                self.post_favorite(body, user_id)
            elif path == "/api/folders":
                self.post_folder(body, user_id)
            else:
                self.send_json({"error": "找不到這個 API"}, 404)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as error:
            self.send_json({"error": str(error)}, 400)
        except sqlite3.IntegrityError as error:
            self.send_json({"error": f"資料未能儲存：{error}"}, 400)
        except Exception as error:  # noqa: BLE001 - return a useful local API response
            self.send_json({"error": f"伺服器發生錯誤：{error}"}, 500)

    def do_PUT(self) -> None:
        path = unquote(urlsplit(self.path).path)
        try:
            user_id = self.authenticated_user_id()
            if user_id is None:
                self.send_json({"error": "請先登入"}, 401)
                return
            body = self.read_json()
            if path == "/api/settings":
                self.put_settings(body, user_id)
            elif path == "/api/favorites":
                self.post_favorite(body, user_id)
            else:
                self.send_json({"error": "找不到這個 API"}, 404)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as error:
            self.send_json({"error": str(error)}, 400)
        except sqlite3.IntegrityError as error:
            self.send_json({"error": f"資料未能儲存：{error}"}, 400)
        except Exception as error:  # noqa: BLE001
            self.send_json({"error": f"伺服器發生錯誤：{error}"}, 500)

    def do_DELETE(self) -> None:
        path = unquote(urlsplit(self.path).path)
        try:
            user_id = self.authenticated_user_id()
            if user_id is None:
                self.send_json({"error": "請先登入"}, 401)
                return
            if path.startswith("/api/favorites/"):
                self.delete_favorite(path.rsplit("/", 1)[-1], user_id)
            elif path.startswith("/api/folders/"):
                self.delete_folder(path.rsplit("/", 1)[-1], user_id)
            else:
                self.send_json({"error": "找不到這個 API"}, 404)
        except (ValueError, TypeError) as error:
            self.send_json({"error": str(error)}, 400)
        except Exception as error:  # noqa: BLE001
            self.send_json({"error": f"伺服器發生錯誤：{error}"}, 500)

    def get_bootstrap(self, user_id: str) -> None:
        cloud_profile = CLOUD_STORE.get_profile(user_id) if CLOUD_STORE is not None else None
        with connect_db() as connection:
            require_user(connection, user_id)
            if cloud_profile is None:
                settings = connection.execute(
                    "SELECT taste_level, eats_spicy, default_servings FROM personal_settings WHERE user_id = ?",
                    (user_id,),
                ).fetchone()
                if settings is None:
                    settings = {"taste_level": "medium", "eats_spicy": 0, "default_servings": 2}
                equipment_ids = [
                    row[0]
                    for row in connection.execute(
                        "SELECT equipment_id FROM user_equipment WHERE user_id = ?", (user_id,)
                    )
                ]
            else:
                settings = cloud_profile["settings"]
                equipment_ids = cloud_profile["equipment_ids"]
            payload = {
                "user_id": user_id,
                "settings": {
                    "taste_level": settings["taste_level"],
                    "eats_spicy": bool(settings["eats_spicy"]),
                    "default_servings": int(settings["default_servings"]),
                },
                "equipment_ids": equipment_ids,
                "equipment": [dict(row) for row in connection.execute(
                    "SELECT id, name, category FROM equipment ORDER BY category, id"
                )],
                "ingredients": [dict(row) for row in connection.execute(
                    "SELECT id, name, category FROM ingredients ORDER BY category, name"
                )],
                "seasonings": [dict(row) for row in connection.execute(
                    "SELECT id, name, category, is_spicy FROM seasonings ORDER BY category, id"
                )],
            }
        self.send_json(payload)

    def put_settings(self, body: dict[str, object], user_id: str) -> None:
        taste_level = body.get("taste_level")
        eats_spicy = body.get("eats_spicy")
        servings = body.get("default_servings", 2)
        equipment_ids = body.get("equipment_ids", [])
        if taste_level not in {"light", "medium", "strong"}:
            raise ValueError("口味濃淡請選清淡、適中或重口味")
        if type(eats_spicy) is not bool:
            raise ValueError("是否吃辣必須是布林值")
        if type(servings) is not int or servings < 1 or servings > 20:
            raise ValueError("預設份數需介於 1 至 20")
        if not isinstance(equipment_ids, list) or any(type(item) is not int for item in equipment_ids):
            raise ValueError("器具清單格式錯誤")
        if CLOUD_STORE is not None:
            CLOUD_STORE.save_profile(user_id, taste_level, eats_spicy, servings, equipment_ids)
            self.send_json({"saved": True})
            return
        with connect_db() as connection:
            require_user(connection, user_id)
            connection.execute(
                """INSERT INTO personal_settings (user_id, taste_level, eats_spicy, default_servings)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(user_id) DO UPDATE SET taste_level=excluded.taste_level,
                     eats_spicy=excluded.eats_spicy, default_servings=excluded.default_servings,
                     updated_at=CURRENT_TIMESTAMP""",
                (user_id, taste_level, int(eats_spicy), servings),
            )
            connection.execute("DELETE FROM user_equipment WHERE user_id = ?", (user_id,))
            connection.executemany(
                "INSERT INTO user_equipment (user_id, equipment_id) VALUES (?, ?)",
                [(user_id, equipment_id) for equipment_id in sorted(set(equipment_ids))],
            )
        self.send_json({"saved": True})

    def post_match(self, body: dict[str, object], user_id: str) -> None:
        ingredient_ids = body.get("ingredient_ids", [])
        seasoning_ids = body.get("seasoning_ids", [])
        servings = body.get("servings")
        if not isinstance(ingredient_ids, list) or not isinstance(seasoning_ids, list):
            raise ValueError("食材與調味料請使用清單格式")
        user_options, default_servings = matcher_user_options(user_id)
        if servings is None and default_servings is not None:
            servings = default_servings
        with RecipeMatcher.from_path(DATABASE_PATH) as matcher:
            results = matcher.match(
                **user_options,
                available_ingredient_ids=ingredient_ids,
                available_seasoning_ids=seasoning_ids,
                cuisine_filter=str(body.get("cuisine_filter", "any")),
                servings=servings if servings is None else int(servings),
            )
        self.send_json({"results": results})

    def post_recipe_detail(self, body: dict[str, object], user_id: str) -> None:
        slug = str(body.get("slug", ""))
        favorite_folder_id = None
        cloud_profile = None
        with connect_db() as connection:
            require_user(connection, user_id)
            recipe = connection.execute("SELECT * FROM recipes WHERE slug = ?", (slug,)).fetchone()
            if recipe is None:
                self.send_json({"error": "找不到這道食譜"}, 404)
                return
            ingredients = [dict(row) for row in connection.execute(
                """SELECT i.id AS ingredient_id, i.name, i.category, ri.quantity_value, ri.quantity_text,
                          ri.unit, COALESCE(ri.is_required, 1) AS is_required, ri.is_primary, ri.preparation_note
                   FROM recipe_ingredients ri JOIN ingredients i ON i.id=ri.ingredient_id
                   WHERE ri.recipe_id=? ORDER BY ri.is_primary DESC, i.name""",
                (recipe["id"],),
            )]
            seasonings = [dict(row) for row in connection.execute(
                """SELECT s.id AS seasoning_id, s.name, s.category, s.is_spicy,
                          rs.quantity_value, rs.quantity_text, rs.unit, rs.is_required, rs.taste_adjustable
                   FROM recipe_seasonings rs JOIN seasonings s ON s.id=rs.seasoning_id
                   WHERE rs.recipe_id=? ORDER BY s.name""",
                (recipe["id"],),
            )]
            equipment_rows = connection.execute(
                """SELECT e.id, e.name, re.requirement_group
                   FROM recipe_equipment re JOIN equipment e ON e.id=re.equipment_id
                   WHERE re.recipe_id=? ORDER BY re.requirement_group, e.name""",
                (recipe["id"],),
            ).fetchall()
            equipment_groups: dict[int, list[dict[str, object]]] = {}
            for row in equipment_rows:
                equipment_groups.setdefault(int(row["requirement_group"]), []).append(
                    {"id": row["id"], "name": row["name"]}
                )
            steps = [dict(row) for row in connection.execute(
                "SELECT step_number, instruction, duration_min FROM recipe_steps WHERE recipe_id=? ORDER BY step_number",
                (recipe["id"],),
            )]
            if CLOUD_STORE is None:
                favorite = connection.execute(
                    "SELECT folder_id FROM recipe_favorites WHERE user_id=? AND recipe_id=?",
                    (user_id, recipe["id"]),
                ).fetchone()
                favorite_folder_id = favorite["folder_id"] if favorite else None

        if CLOUD_STORE is not None:
            context = CLOUD_STORE.get_recipe_context(user_id, slug)
            favorite_folder_id = context["favorite_folder_id"]
            cloud_profile = context["profile"]

        available_ingredients = body.get("ingredient_ids", [item["ingredient_id"] for item in ingredients])
        available_seasonings = body.get("seasoning_ids", [item["seasoning_id"] for item in seasonings])
        user_options, default_servings = (
            matcher_options_from_profile(cloud_profile)
            if cloud_profile is not None else matcher_user_options(user_id)
        )
        servings = body.get("servings")
        if servings is None and default_servings is not None:
            servings = default_servings
        for ingredient in ingredients:
            ingredient["adjusted_quantity_value"], ingredient["adjusted_quantity_text"] = scaled_ingredient_quantity(
                ingredient["quantity_value"], ingredient["quantity_text"], recipe["base_servings"], servings
            )
        with RecipeMatcher.from_path(DATABASE_PATH) as matcher:
            match = next(
                item for item in matcher.match(
                    **user_options,
                    available_ingredient_ids=available_ingredients,
                    available_seasoning_ids=available_seasonings,
                    cuisine_filter=str(recipe["cuisine_type"]),
                    servings=servings,
                ) if item["slug"] == slug
            )
        self.send_json({
            "recipe": {
                "id": recipe["id"], "slug": recipe["slug"], "name": recipe["name"],
                "cuisine_type": recipe["cuisine_type"], "description": recipe["description"],
                "cook_time_min": recipe["cook_time_min"], "base_servings": recipe["base_servings"],
                "base_servings_text": recipe["base_servings_text"] if "base_servings_text" in recipe.keys() else None,
                "cuisine_label": recipe["cuisine_label"] if "cuisine_label" in recipe.keys() else None,
                "image_path": recipe["image_path"],
                "source_name": recipe["source_name"], "source_url": recipe["source_url"],
                "source_license": recipe["source_license"],
            },
            "ingredients": ingredients,
            "seasonings": seasonings,
            "equipment_groups": [
                {"requirement_group": group_id, "options": options}
                for group_id, options in equipment_groups.items()
            ],
            "steps": steps,
            "favorite_folder_id": favorite_folder_id,
            "match": match,
        })

    def get_folders(self, user_id: str) -> None:
        if CLOUD_STORE is not None:
            self.send_json({"folders": CLOUD_STORE.list_folders(user_id)})
            return
        with connect_db() as connection:
            require_user(connection, user_id)
            folders = [dict(row) for row in connection.execute(
                """SELECT ff.id, ff.name, COUNT(rf.recipe_id) AS recipe_count
                   FROM favorite_folders ff LEFT JOIN recipe_favorites rf ON rf.folder_id=ff.id
                   WHERE ff.user_id=? GROUP BY ff.id ORDER BY ff.id""",
                (user_id,),
            )]
        self.send_json({"folders": folders})

    def get_library(self, user_id: str) -> None:
        if CLOUD_STORE is not None:
            library = CLOUD_STORE.get_library(user_id)
            stored = library["favorites"]
            folders = library["folders"]
            if not stored:
                self.send_json({"favorites": [], "folders": folders})
                return
            slugs = [item["recipe_slug"] for item in stored]
            placeholders = ",".join("?" for _ in slugs)
            with connect_db() as connection:
                rows = connection.execute(
                    f"""SELECT id,slug,name,cuisine_type,cuisine_label,description,cook_time_min,
                               base_servings,base_servings_text,image_path
                        FROM recipes WHERE slug IN ({placeholders})""",
                    slugs,
                ).fetchall()
            recipes = {row["slug"]: dict(row) for row in rows}
            favorites = [
                {
                    **recipes[item["recipe_slug"]],
                    "folder_id": item["folder_id"],
                    "folder_name": item["folder_name"],
                }
                for item in stored if item["recipe_slug"] in recipes
            ]
            self.send_json({"favorites": favorites, "folders": folders})
            return
        with connect_db() as connection:
            require_user(connection, user_id)
            favorites = [dict(row) for row in connection.execute(
                """SELECT r.id,r.slug,r.name,r.cuisine_type,r.cuisine_label,r.description,
                          r.cook_time_min,r.base_servings,r.base_servings_text,r.image_path,
                          rf.folder_id,ff.name AS folder_name
                   FROM recipe_favorites rf JOIN recipes r ON r.id=rf.recipe_id
                   LEFT JOIN favorite_folders ff ON ff.id=rf.folder_id
                   WHERE rf.user_id=? ORDER BY rf.created_at DESC,r.name""",
                (user_id,),
            )]
            folders = [dict(row) for row in connection.execute(
                """SELECT ff.id,ff.name,COUNT(rf.recipe_id) AS recipe_count
                   FROM favorite_folders ff LEFT JOIN recipe_favorites rf ON rf.folder_id=ff.id
                   WHERE ff.user_id=? GROUP BY ff.id ORDER BY ff.id""",
                (user_id,),
            )]
        self.send_json({"favorites": favorites, "folders": folders})

    def get_favorites(self, user_id: str, folder_id_value: str | None) -> None:
        if CLOUD_STORE is not None:
            folder_id = None
            if folder_id_value not in (None, "all", ""):
                folder_id = int(folder_id_value)
            stored = CLOUD_STORE.list_favorites(user_id, folder_id)
            if not stored:
                self.send_json({"favorites": []})
                return
            slugs = [item["recipe_slug"] for item in stored]
            placeholders = ",".join("?" for _ in slugs)
            with connect_db() as connection:
                rows = connection.execute(
                    f"""SELECT id,slug,name,cuisine_type,cuisine_label,description,cook_time_min,base_servings,base_servings_text,image_path
                        FROM recipes WHERE slug IN ({placeholders})""",
                    slugs,
                ).fetchall()
            recipes = {row["slug"]: dict(row) for row in rows}
            favorites = []
            for item in stored:
                recipe = recipes.get(item["recipe_slug"])
                if recipe is not None:
                    favorites.append({
                        **recipe,
                        "folder_id": item["folder_id"],
                        "folder_name": item["folder_name"],
                    })
            self.send_json({"favorites": favorites})
            return
        with connect_db() as connection:
            require_user(connection, user_id)
            sql = """SELECT r.id, r.slug, r.name, r.cuisine_type, r.cuisine_label, r.description,
                            r.cook_time_min, r.base_servings, r.base_servings_text, r.image_path, rf.folder_id, ff.name AS folder_name
                     FROM recipe_favorites rf JOIN recipes r ON r.id=rf.recipe_id
                     LEFT JOIN favorite_folders ff ON ff.id=rf.folder_id
                     WHERE rf.user_id=?"""
            parameters: list[object] = [user_id]
            if folder_id_value not in (None, "all", ""):
                folder_id = int(folder_id_value)
                sql += " AND rf.folder_id=?"
                parameters.append(folder_id)
            sql += " ORDER BY rf.created_at DESC, r.name"
            favorites = [dict(row) for row in connection.execute(sql, parameters)]
        self.send_json({"favorites": favorites})

    def post_folder(self, body: dict[str, object], user_id: str) -> None:
        name = " ".join(str(body.get("name", "")).split())
        if not name or len(name) > 24:
            raise ValueError("資料夾名稱請填 1 至 24 個字")
        if CLOUD_STORE is not None:
            folder_id = CLOUD_STORE.create_folder(user_id, name)
            self.send_json({"id": folder_id, "name": name}, 201)
            return
        with connect_db() as connection:
            require_user(connection, user_id)
            cursor = connection.execute(
                "INSERT INTO favorite_folders (user_id, name) VALUES (?, ?)", (user_id, name)
            )
            folder_id = cursor.lastrowid
        self.send_json({"id": folder_id, "name": name}, 201)

    def delete_folder(self, folder_id_value: str, user_id: str) -> None:
        folder_id = int(folder_id_value)
        if CLOUD_STORE is not None:
            if not CLOUD_STORE.delete_folder(user_id, folder_id):
                raise ValueError("找不到這個收藏資料夾")
            self.send_json({"deleted": True})
            return
        with connect_db() as connection:
            cursor = connection.execute(
                "DELETE FROM favorite_folders WHERE id=? AND user_id=?", (folder_id, user_id)
            )
            if cursor.rowcount == 0:
                raise ValueError("找不到這個收藏資料夾")
        self.send_json({"deleted": True})

    def post_favorite(self, body: dict[str, object], user_id: str) -> None:
        recipe_slug = str(body.get("recipe_slug", ""))
        folder_id = body.get("folder_id")
        with connect_db() as connection:
            require_user(connection, user_id)
            recipe = connection.execute("SELECT id FROM recipes WHERE slug=?", (recipe_slug,)).fetchone()
            if recipe is None:
                raise ValueError("找不到這道食譜")
            if CLOUD_STORE is not None:
                CLOUD_STORE.save_favorite(user_id, recipe_slug, folder_id)
                self.send_json({"saved": True})
                return
            if folder_id is not None:
                owned = connection.execute(
                    "SELECT 1 FROM favorite_folders WHERE id=? AND user_id=?", (folder_id, user_id)
                ).fetchone()
                if owned is None:
                    raise ValueError("收藏資料夾不存在")
            connection.execute(
                """INSERT INTO recipe_favorites (user_id, recipe_id, folder_id) VALUES (?, ?, ?)
                   ON CONFLICT(user_id, recipe_id) DO UPDATE SET folder_id=excluded.folder_id""",
                (user_id, recipe["id"], folder_id),
            )
        self.send_json({"saved": True})

    def delete_favorite(self, recipe_slug: str, user_id: str) -> None:
        if CLOUD_STORE is not None:
            removed = CLOUD_STORE.delete_favorite(user_id, recipe_slug)
            self.send_json({"saved": False, "removed": removed})
            return
        with connect_db() as connection:
            cursor = connection.execute(
                """DELETE FROM recipe_favorites WHERE user_id=?
                   AND recipe_id=(SELECT id FROM recipes WHERE slug=?)""",
                (user_id, recipe_slug),
            )
        self.send_json({"saved": False, "removed": cursor.rowcount > 0})


def main() -> None:
    if not DATABASE_PATH.exists():
        raise SystemExit(f"找不到資料庫：{DATABASE_PATH}；請先執行 python database/build_db.py")
    ensure_auth_schema()
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), RecipeHandler)
    print(f"菜就多煉已啟動：http://{host}:{port}")
    print("按 Ctrl+C 結束")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n伺服器已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
