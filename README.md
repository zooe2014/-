# 菜就多煉

## 手動新增食譜照片

食譜可使用 `recipes.image_path` 顯示照片。照片檔放在 `web/static/images/recipes/`，資料庫存相對於網站靜態目錄的路徑，例如 `/images/recipes/tomato-egg.jpg`。建議使用 JPG、PNG 或 WebP，檔名用英文小寫、數字和連字號，並先縮小到適合網頁顯示的尺寸。

### 只更新本機資料庫

1. 將照片複製到 `web/static/images/recipes/`（沒有資料夾時自行新增）。
2. 用 DB Browser for SQLite 開啟 `data/菜就多煉.sqlite3`，進入 `recipes` 表，找到要更新的食譜，將 `image_path` 設為 `/images/recipes/你的檔名.jpg`，再儲存資料庫。舊資料庫若還沒有此欄位，先啟動一次 `python web/server.py`，程式會自動加入欄位。
3. 重新整理網站即可看到照片。`image_path` 留空時會繼續顯示原本的圖示。

也可以在 DB Browser 的「執行 SQL」頁籤使用下列語法；把路徑與 slug 換成實際值：

```sql
UPDATE recipes
SET image_path = '/images/recipes/tomato-egg.jpg'
WHERE slug = 'tomato-egg';
```

### 讓照片跟著部署保留

把照片檔和修改一併提交到專案，並把相同的 `UPDATE recipes ... WHERE slug = ...;` 加到 `database/recipe_images.sql`。建置資料庫時，程式會在所有食譜匯入完成後套用這些設定。部署會重建食譜資料庫，所以只在本機 SQLite 改資料不會套用到新部署；部署版本必須同時包含照片檔和資料庫路徑設定。請使用自己拍攝或已取得使用權的照片。

## 使用者提供的食譜

執行 `python database/import_user_recipes.py` 可安全匯入使用者整理的九道食譜；新建資料庫時也會自動匯入。未註明份數的食譜會保留原始用量，不按個人預設人數換算。原始資料未提供來源網址，資料庫會標示此限制。蒜香地瓜葉因目前只有名稱、沒有食材與步驟，未建立可供比對的食譜資料。

## 使用者帳號

網站提供帳號註冊、登入與登出。帳號名稱、密碼雜湊和登入工作階段保存在本機且已加入 Git 忽略的 `data/auth.sqlite3`；密碼以 PBKDF2-HMAC-SHA256 雜湊保存，不保存明文。第一次建立帳號會沿用原示範帳號的設定與收藏。登入狀態使用 HttpOnly、SameSite=Strict Cookie，七天後失效。此本機原型尚未提供忘記密碼或密碼重設功能。

## AI 生成食譜草稿

執行 `python database/import_generated_recipes.py` 可冪等新增300道固定草稿，台式、日式、韓式、西式各75道。資料來源欄會標為「AI 生成草稿（待人工確認）」；用量以兩人份作初稿，料理時間為估算，尚未經來源查證或實測。網站料理類型篩選支援這四類。新建資料庫時會自動匯入。

## 線上預覽（Render）

本專案可透過 Render Blueprint 建立免費預覽服務。部署時會依 `database/schema.sql` 與 `database/seed.sql` 重建示範資料，不會使用或上傳本機的 `data/菜就多煉.sqlite3`。

1. 在 Render 連接此 GitHub 專案，使用 repository 內的 `render.yaml` 建立 Blueprint。
2. 確認服務方案為 Free 後建立服務；部署完成後，Render 會提供 `https://<服務名稱>.onrender.com` 網址，可分享給同伴預覽。

這是公開可連線的原型，登入帳號與資料庫檔案會放在服務主機上。Render Free 閒置後可能休眠，重啟或重新部署會重建示範資料，帳號登入資料和使用者設定也不保證保留；此原型未提供密碼重設或正式帳號復原功能，請勿使用重要或重複使用的密碼，也不要放入私密資料。

Render 官方說明：[Blueprint](https://render.com/docs/blueprint-spec)、[免費方案限制](https://render.com/docs/free)。

## HowToCook 食譜資料

目前匯入 HowToCook 的「菠菜炒蛋」、「牛奶滑蛋」、「番茄豆腐蛋花湯」與「涼拌豆腐」共四道食譜，食譜詳情會標示各自原始連結與 Unlicense 授權。匯入採新增方式，不會清除既有收藏或設定。對現有資料庫執行 `python database/import_howtocook.py` 可安全補入；未來用 `database/build_db.py` 建立全新資料庫時也會自動包含。食譜原文：[Anduin2017/HowToCook](https://github.com/Anduin2017/HowToCook)。
