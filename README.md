# 菜就多煉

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
