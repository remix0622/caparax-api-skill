# Caparax API Skill

在 Codex 或 Claude Code 裡用自然語言搜尋 Caparax 共享建議書、下載核准的原檔、生成建議書，或操作已授權的 CRM 資料。內附的 API 工具使用 Python 3 標準函式庫。

## 安裝到 Codex

把這句話貼給 Codex：

```text
請用 $skill-installer 安裝 https://github.com/remix0622/caparax-api-skill/tree/v1.0.0/skills/caparax-api
```

也可以[下載 v1.0.0 ZIP](https://github.com/remix0622/caparax-api-skill/releases/download/v1.0.0/caparax-api-v1.0.0.zip)，解壓後把整個 `caparax-api` 資料夾放入專案的 `.agents/skills/`。開啟新的 Codex 對話即可使用。

## 安裝到 Claude Code

[下載 v1.0.0 ZIP](https://github.com/remix0622/caparax-api-skill/releases/download/v1.0.0/caparax-api-v1.0.0.zip)，解壓後將整個 `caparax-api` 資料夾放到下列其中一處。放好後，`SKILL.md` 應直接位於 `caparax-api/` 下。

| 使用範圍 | 安裝位置 |
| --- | --- |
| 個人所有專案 | `~/.claude/skills/caparax-api/` |
| 單一專案 | 專案根目錄下的 `.claude/skills/caparax-api/` |

依下方說明設定金鑰，從能讀取該環境變數的終端機啟動 Claude Code，再輸入：

```text
/caparax-api 查詢 /me，告訴我有沒有搜尋和下載共享建議書的權限。
```

[Claude Code 官方安裝與呼叫說明](https://code.claude.com/docs/en/skills)

## 在 Claude 網頁版上傳

啟用程式碼執行功能後，前往 **Customize → Skills**，選擇上傳自訂 skill，直接上傳同一份 [v1.0.0 ZIP](https://github.com/remix0622/caparax-api-skill/releases/download/v1.0.0/caparax-api-v1.0.0.zip) 並啟用。可以先請 Claude「用 caparax-api 說明搜尋共享建議書需要哪些權限」。

要實際查詢或下載，網頁版的程式碼執行環境必須能連到 `api.caparax.app`，並能安全讀取 `CAPARAX_API_KEY`。如果金鑰設在自己的電腦上，請使用上方的 Claude Code 步驟。[Claude 自訂 Skills 說明](https://support.claude.com/en/articles/12512180-use-skills-in-claude) · [執行環境與網路設定](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)

## 連接自己的 Caparax 帳號

在 Caparax 的「帳號設定 → 帳號安全 → API 與整合」建立 API Key。將完整金鑰存入執行環境的秘密設定，以 `CAPARAX_API_KEY` 環境變數提供給 Codex 或 Claude Code。只有 Key 獲授權的功能與資料可供使用。

先在 Codex 確認連線：

```text
使用 $caparax-api 查詢 /me，告訴我有沒有搜尋和下載共享建議書的權限。
```

查詢範例：

```text
使用 $caparax-api 找安達傳承守創豐成的美元建議書，5 年繳，總保費 30,000 美元。請列出符合的年齡與提取方案。
```
