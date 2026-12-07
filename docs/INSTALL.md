# 安裝 CangNext / Installation

## 系統需求

- Windows x64，已測試小狼毫 Weasel 0.17.4（librime 1.13.1）。
- 已有小狼毫的標準倉頡五代、拼音、Lua 及 prediction components。
- 安裝時需要網絡下載固定版本的公開聯想資料庫；輸入時不需要網絡。

## 自動安裝

解壓 GitHub 下載檔，於該資料夾執行：

```powershell
.\install.ps1
```

安裝器先驗證下載資料庫 SHA-256，再把 CangNext 檔案放入 `%APPDATA%\Rime`。預設不覆寫不同內容的既有 CangNext 檔案；升級可使用 `-Update`。如使用自訂 Rime 資料夾，可指定 `-UserDir`。若系統政策不容許執行下載的腳本，請直接使用下列手動方式。

## 手動安裝

1. 在小狼毫通知區選「用戶資料夾」，確認真正的 Rime 使用者資料夾（通常為 `%APPDATA%\Rime`）。
2. 將本專案 `rime/` 裏的 `cangnext.schema.yaml` 複製到用戶資料夾；將 `rime/lua/` 內 CangNext 檔案複製到用戶資料夾的 `lua/`。不要覆寫其他方案。
3. 從 [Rime 官方聯想資料庫](https://github.com/rime/librime-predict/releases/download/data-1.0/predict.db) 下載 `predict.db`，確認 SHA-256 為 `2a5a2b7c77f8f3d7c0836dfc8fd8b791ac2574d8bd93a3a2baaae1ee4861f5be`，改名為 `predict-cangnext.db` 並放在用戶資料夾。
4. 右擊小狼毫通知區圖示，選「輸入法設定」，勾選 CangNext 並重新部署。以 Rime 方案選單選用 CangNext。

## 更新及移除

更新前建議自行備份 Rime 資料夾。若不再使用，在輸入法設定取消勾選 CangNext，然後重新部署。只需移除 `cangnext.schema.yaml`、`predict-cangnext.db` 以及 `lua/` 內名稱以 `cangnext_` 或 `cangnext-beep-` 開頭的本專案檔案；切勿移除其他 Rime 方案或私人字典。

## Troubleshooting

- No CangNext in the menu: ensure the schema is in the active Rime user directory; add it using Weasel's input settings and redeploy.
- No beep: the supplied native adapter is x64 only; Windows sound settings may mute it. Invalid-code rejection still works without the adapter.
- Missing predictions: verify `predict-cangnext.db` and the Weasel prediction plugin. Open the schema menu and enable prediction.
- If reporting a problem, include your Weasel version and the exact Cangjie code — never share your personal dictionary.
