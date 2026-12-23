# Caparax API Skill

在 Codex 或 Claude Code 裡用自然語言搜尋 Caparax 共享建議書、下載原檔、生成建議書、查詢產品逐年數值，或查詢與修改已授權的 CRM 資料。內附的 API 工具使用 Python 3 標準函式庫。

## 安裝到 Codex

把這句話貼給 Codex：

```text
請用 $skill-installer 安裝 https://github.com/remix0622/caparax-api-skill/tree/v1.1.0/skills/caparax-api
```

也可以[下載 v1.1.0 ZIP](https://github.com/remix0622/caparax-api-skill/releases/download/v1.1.0/caparax-api-v1.1.0.zip)，解壓後把整個 `caparax-api` 資料夾放入專案的 `.agents/skills/`。開啟新的 Codex 對話即可使用。

## 安裝到 Claude Code

在 Claude Code 裡輸入這一行（需 Claude Code 2.1.275 以上）：

```text
/plugin install caparax-api --marketplace remix0622/caparax-api-skill
```

或在終端機執行：

```sh
claude plugin install caparax-api --marketplace remix0622/caparax-api-skill
```

裝好後設定金鑰（見下方「連接自己的 Caparax 帳號」），重新開啟 Claude Code，輸入：

```text
/caparax-api:caparax-api 查詢 /me，告訴我有沒有搜尋和下載共享建議書的權限。
```

之後也可以直接用自然語言要求，例如「用 caparax-api 找安達傳承守創豐成的建議書」。日後更新：`/plugin update caparax-api`。

<details>
<summary>手動安裝（不使用 plugin）</summary>

```sh
curl -fsSL -o /tmp/caparax-api.zip https://github.com/remix0622/caparax-api-skill/releases/download/v1.1.0/caparax-api-v1.1.0.zip \
  && unzip -o /tmp/caparax-api.zip -d ~/.claude/skills/
```

只想裝在單一專案時，把 `~/.claude/skills/` 換成專案根目錄的 `.claude/skills/`。手動安裝的呼叫方式是 `/caparax-api`。[Claude Code Skills 官方說明](https://code.claude.com/docs/en/skills)

</details>

## 在 Claude 網頁版上傳

啟用程式碼執行功能後，前往 **Customize → Skills**，選擇上傳自訂 skill，直接上傳同一份 [v1.1.0 ZIP](https://github.com/remix0622/caparax-api-skill/releases/download/v1.1.0/caparax-api-v1.1.0.zip) 並啟用。可以先請 Claude「用 caparax-api 說明搜尋共享建議書需要哪些權限」。

要實際查詢或下載，網頁版的程式碼執行環境必須能連到 `api.caparax.app`，並能安全讀取 `CAPARAX_API_KEY`。如果金鑰設在自己的電腦上，請使用上方的 Claude Code 步驟。[Claude 自訂 Skills 說明](https://support.claude.com/en/articles/12512180-use-skills-in-claude) · [執行環境與網路設定](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)

## 連接自己的 Caparax 帳號

在 Caparax 的「帳號設定 → 帳號安全 → API 與整合」建立 API Key。將完整金鑰存入執行環境的秘密設定，以 `CAPARAX_API_KEY` 環境變數提供給 Codex 或 Claude Code。只有 Key 獲授權的功能與資料可供使用。

修改資料需要在該 Key 的設定開啟「允許寫入」（預設關閉）。**寫入送出就會生效**，網站不會再請你核准，也不會自動復原；AI 會先列出要改的內容，等你同意才送出。生成建議書與註解會扣點。聯絡方式、生日、保單號碼等個資預設不提供給 AI，需要時在同一處開啟。

在自己的 Mac 上用 Claude Code 時，最簡單的做法是寫進 shell 設定檔，之後每次開終端機都會自動帶入：

```sh
echo 'export CAPARAX_API_KEY="貼上你的金鑰"' >> ~/.zshrc && source ~/.zshrc
```

先在 Codex 確認連線：

```text
使用 $caparax-api 查詢 /me，告訴我有沒有搜尋和下載共享建議書的權限。
```

查詢範例：

```text
使用 $caparax-api 找安達傳承守創豐成的美元建議書，5 年繳，總保費 30,000 美元。請列出符合的年齡與提取方案。
```
