# 星語塔羅 Starlight Tarot ✦

使用 **FastAPI + Jinja2 + AI 個人化解牌（Gemini / OpenAI）+ 雲端 Postgres（Supabase / Neon）** 打造的繁體中文塔羅占卜網站，並已預先設定好 **Vercel** 部署架構。

## 功能特色
- **兩種牌陣**：單張每日運勢（`single`）、三張時間之流「過去／現在／未來」（`three_card`）
- **內建 22 張大阿爾克那繁體中文牌庫**：含正／逆位與關鍵字（即使尚未設定 API Key 也能運作）
- **AI 個人化深度解牌**：支援 **Google Gemini** 或 **OpenAI**（透過 `.env` 切換，未填金鑰自動降級為內建牌義）
- **互動式 API 文件**：內建 FastAPI Swagger UI，網址為 `/docs`
- **雲端資料庫紀錄**：提供 `schema.sql`，可直接匯入 **Supabase** 或 **Neon Postgres** 保存歷史占卜紀錄（`/history`、`GET /api/readings`）
- **神秘星空／深紫燙金 UI**：響應式排版、翻牌進場動畫與逆位旋轉呈現

---

## 專案結構

```text
python1151219/
├── api/index.py          # Vercel Serverless Function 進入點
├── app/
│   ├── main.py           # FastAPI 主程式與所有路由
│   ├── config.py         # 環境變數讀取
│   ├── db.py             # Postgres（Supabase / Neon）連線與 CRUD
│   ├── data/tarot_cards.json
│   ├── services/
│   │   ├── tarot_service.py
│   │   └── ai_service.py
│   ├── templates/        # Jinja2 HTML 模板
│   └── static/           # styles.css、app.js
├── schema.sql            # Postgres 建表 SQL
├── .env.example          # 環境變數範本（不含真實金鑰）
├── .gitignore            # 排除 .env、.venv、__pycache__
├── requirements.txt
└── vercel.json
```

---

## 一、本機啟動教學（Windows PowerShell）

```powershell
# 1. 建立並啟用虛擬環境
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. 安裝套件
pip install -r requirements.txt

# 3. 複製環境變數範本
Copy-Item .env.example .env
# 編輯 .env，填入你的 GEMINI_API_KEY（或 OPENAI_API_KEY）與 DATABASE_URL

# 4. 啟動開發伺服器
uvicorn app.main:app --reload
```

打開瀏覽器：
- 首頁：http://127.0.0.1:8000
- 歷史紀錄：http://127.0.0.1:8000/history
- 互動式 API 文件：http://127.0.0.1:8000/docs

---

## 二、設定雲端 Postgres（Supabase 或 Neon）

1. 註冊並建立一個免費專案（**Supabase** 或 **Neon** 皆可）。
2. 打開後台的 **SQL Editor**，把本專案根目錄的 `schema.sql` 整段貼上並執行，建立 `tarot_readings` 資料表。
3. 複製連線字串（**建議選用 Pooler / 連線池 URL**，較適合 Vercel Serverless）。
4. 將該網址貼到本機 `.env` 的 `DATABASE_URL=` 後方。

---

## 三、上傳到 GitHub（私有 Repo）

> ⚠️ **上傳前務必確認 `.env` 沒有出現在 `git status` 中！**

```powershell
git init
git add .
git status   # 檢查清單中絕對不能出現 .env
git commit -m "feat: initial Starlight Tarot FastAPI app"
git branch -M main
git remote add origin https://github.com/<你的帳號>/<你的私有repo名稱>.git
git push -u origin main
```

---

## 四、部署到 Vercel

1. 登入 [Vercel](https://vercel.com/) → **Add New... → Project**。
2. 匯入你剛剛建立的 GitHub **私有 Repo**。
3. 在 **Environment Variables** 依序加入：
   - `AI_PROVIDER`：`gemini`（或 `openai`）
   - `GEMINI_API_KEY`：你的 Gemini 金鑰（若用 OpenAI 則改填 `OPENAI_API_KEY`）
   - `DATABASE_URL`：你的 Supabase / Neon Pooler 連線字串
4. 點擊 **Deploy**，等待建置完成即可取得你的專屬網址（`*.vercel.app`）！
5. 之後只要 `git push` 到 `main` 分支，Vercel 就會自動重新部署。
