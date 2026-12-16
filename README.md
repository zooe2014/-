# 菜就多煉

## 手動新增食譜照片

食譜可使用 `recipes.image_path` 顯示照片。原始照片放在 `web/static/images/recipes/`，資料庫建置時會優先使用 `optimized/` 中的 WebP 壓縮圖。新增照片後執行 `python database/optimize_recipe_images.py` 產生壓縮圖，再設定食譜圖片路徑。

### 只更新本機資料庫

1. 將照片複製到 `web/static/images/recipes/`（沒有資料夾時自行新增）。
2. 執行 `python database/optimize_recipe_images.py`，再用 DB Browser for SQLite 開啟 `data/菜就多煉.sqlite3`，進入 `recipes` 表，將 `image_path` 設為 `/images/recipes/optimized/你的檔名.jpg.webp`，再儲存資料庫。舊資料庫若還沒有此欄位，先啟動一次 `python web/server.py`，程式會自動加入欄位。
3. 重新整理網站即可看到照片。`image_path` 留空時會繼續顯示原本的圖示。

也可以在 DB Browser 的「執行 SQL」頁籤使用下列語法；把路徑與 slug 換成實際值：

```sql
UPDATE recipes
SET image_path = '/images/recipes/tomato-egg.jpg'
WHERE slug = 'tomato-egg';
```

### 讓照片跟著部署保留

把原始照片、`optimized/` 中產生的 WebP 圖和修改一併提交到專案，並把相同的 `UPDATE recipes ... WHERE slug = ...;` 加到 `database/recipe_images.sql`（SQL 使用原始照片路徑）。建置資料庫時會優先切換到對應的 WebP 圖。部署會重建食譜資料庫，所以只在本機 SQLite 改資料不會套用到新部署；部署版本必須同時包含照片檔和資料庫路徑設定。請使用自己拍攝或已取得使用權的照片。

## 使用者提供的食譜

執行 `python database/import_user_recipes.py` 可安全匯入使用者整理的九道食譜；新建資料庫時也會自動匯入。未註明份數的食譜會保留原始用量，不按個人預設人數換算。原始資料未提供來源網址，資料庫會標示此限制。蒜香地瓜葉因目前只有名稱、沒有食材與步驟，未建立可供比對的食譜資料。

食譜的份數換算基準使用 `recipes.base_servings`；原始產量描述保留在 `base_servings_text`。使用者指定的換算基準集中記錄在 `database/recipe_servings.sql`，建置資料庫時會在食譜匯入後套用。

使用者提供的料理限定替代建議整理在 `database/user_recipe_substitutions.json`，由 `database/import_docx_substitutions.py` 匯入；建置資料庫時會在食譜匯入後自動套用。含多項原食材或組合替代的建議不會被拆開匯入，以免顯示不正確的替代關係。

## 使用者帳號

網站提供帳號註冊、登入與登出。沒有設定雲端資料庫時，帳號憑證和登入工作階段保存在本機且已加入 Git 忽略的 `data/auth.sqlite3`；密碼以 PBKDF2-HMAC-SHA256 雜湊保存，不保存明文。登入狀態使用 HttpOnly、SameSite=Strict Cookie，七天後失效。此原型尚未提供忘記密碼或密碼重設功能。

## AI 生成食譜草稿

執行 `python database/import_generated_recipes.py` 可冪等新增300道固定草稿，台式、日式、韓式、西式各75道。資料來源欄會標為「AI 生成草稿（待人工確認）」；用量以兩人份作初稿，料理時間為估算，尚未經來源查證或實測。網站料理類型篩選支援這四類。新建資料庫時會自動匯入。

## 線上預覽（Render）

本專案可透過 Render Blueprint 建立免費網站服務。部署時會依 `database/schema.sql` 與 `database/seed.sql` 重建食譜目錄，不會使用或上傳本機的 `data/菜就多煉.sqlite3`。使用者資料可另外存到 Supabase PostgreSQL：在 Render Web Service 的 Environment 新增 `SUPABASE_DATABASE_URL`，值設為 Supabase Dashboard「Connect」提供的 PostgreSQL 連線 URI。建議使用 Shared Pooler 的 URI，並將密碼留在 Render 環境變數中，不要提交到 Git 或貼在聊天中。未設定時，程式使用本機 SQLite。

1. 在 Render 連接此 GitHub 專案，使用 repository 內的 `render.yaml` 建立 Blueprint。
2. 確認服務方案為 Free 後建立服務；部署完成後，Render 會提供 `https://<服務名稱>.onrender.com` 網址，可分享給同伴預覽。

Render Free 網站閒置時可能休眠；接上 Supabase 後，帳號、偏好設定、器具和收藏會保存在 PostgreSQL，而食譜目錄會由部署重新建立。本機或舊 Render SQLite 裡的帳號不會自動搬到 Supabase，請在完成連線後於雲端重新註冊。Supabase Free 資料庫有 500 MB 上限，低活動時可能在一週後暫停；暫停的專案可在一年內從 Dashboard 恢復。這是學習原型，請勿使用重要或重複使用的密碼，也不要放入私密資料。

Render 官方說明：[Blueprint](https://render.com/docs/blueprint-spec)、[免費方案限制](https://render.com/docs/free)。Supabase 官方說明：[Free 方案](https://supabase.com/docs/guides/platform/billing-on-supabase)、[Free 專案暫停與恢復](https://supabase.com/docs/guides/platform/free-project-pausing)、[Postgres 連線設定](https://supabase.com/docs/guides/database/connecting-to-postgres)。

## HowToCook 食譜資料

目前匯入 HowToCook 的「菠菜炒蛋」、「牛奶滑蛋」、「番茄豆腐蛋花湯」與「涼拌豆腐」共四道食譜，食譜詳情會標示各自原始連結與 Unlicense 授權。匯入採新增方式，不會清除既有收藏或設定。對現有資料庫執行 `python database/import_howtocook.py` 可安全補入；未來用 `database/build_db.py` 建立全新資料庫時也會自動包含。食譜原文：[Anduin2017/HowToCook](https://github.com/Anduin2017/HowToCook)。
