<p align="center">
  <img src="assets/banner.svg" alt="CangNext｜新世代倉頡" width="100%">
</p>

<p align="center"><b>為港澳用家與廣東話日常打字而設的倉頡輸入方案。</b><br>
A modern Cangjie experience for Traditional Chinese and Cantonese.</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.7.0--beta-087F8C" alt="Version 0.7.0 beta">
  <img src="https://img.shields.io/badge/Windows-Weasel-0078D4" alt="Windows Weasel">
  <img src="https://img.shields.io/badge/Cangjie-CJ3%20%2B%20CJ5-6466E9" alt="Cangjie 3 and 5">
  <img src="https://img.shields.io/badge/license-GPL--3.0-2C974B" alt="GPL 3.0">
</p>

<p align="center"><a href="#快速安裝">快速安裝</a> · <a href="#打字體驗">打字體驗</a> · <a href="docs/INSTALL.md">完整指南</a> · <a href="docs/TESTING.md">測試結果</a> · <a href="#english">English</a></p>

<p align="center"><a href="https://github.com/kleo66/CangNext/releases/tag/v0.7.0"><img src="https://img.shields.io/badge/Download-Windows%20x64%20%7C%20v0.7.0-087F8C?style=for-the-badge" alt="Download CangNext for Windows"></a></p>

## 為甚麼是 CangNext？

打倉頡多年，最順手的輸入法往往不是功能最多的，而是懂得把你想打的字放在前面。CangNext 建基於開源 Rime／小狼毫，以香港、澳門及廣東話用字習慣為重點，兼顧傳統倉頡三代和五代的拆碼習慣。

- **廣東話優先** — 以粵典公開語料頻率調整字詞排序，常用繁體字更容易選到。
- **兩碼快打** — 常用字以頭碼補全，同時保留真實倉頡碼；不是模糊猜字。
- **三代、五代兼容** — 例如 `igp`、`iogp` 均可打出「應」。
- **錯碼即時提示** — 無效按鍵立即拒絕；無候選時 Space 清空而不會誤提交英文字母。
- **自然聯想** — 例如「點 → 解」、「台 → 灣」、「數 → 字」。
- **乾淨標點與中英切換** — 中文句號直接出 `。`，`@` 等常用符號直接輸出。
- **本機操作** — 排序、聯想及錯碼檢查在本機運行；CangNext 不包含網絡遙測或私人字典收集功能。

## 快速安裝

**目前支援：** Windows x64，已於 [小狼毫 Weasel 0.17.4](https://github.com/rime/weasel/releases/tag/0.17.4) 測試。此為獨立輸入方案，並非新的完整輸入法引擎。其他平台及架構尚未驗證。

1. 安裝並啟用小狼毫（Rime）。
2. 到 [v0.7.0 下載頁](https://github.com/kleo66/CangNext/releases/tag/v0.7.0) 下載 `CangNext-v0.7.0-Windows-x64.zip`，解壓縮。
3. 於解壓後的資料夾開啟 PowerShell，執行 ` .\install.ps1`。若系統阻止執行，請參考 [手動安裝](docs/INSTALL.md#手動安裝)；無需更改全系統安全設定。
4. 在小狼毫通知區圖示選「輸入法設定」，勾選 **CangNext｜新世代倉頡**，再重新部署。
5. 用 F4（或 Ctrl＋反引號）打開 Rime 方案選單，選 CangNext。

安裝器只更新 CangNext 專屬檔案，不修改現有倉頡、自訂方案、使用者字典或 `default.custom.yaml`。

## 打字體驗

| 輸入 | 預期結果 |
| --- | --- |
| `ql`（手中） | 排 |
| `lv` | 數 |
| `igp` 或 `iogp` | 應 |
| `hoami` | 得 |
| `hoahi` | 拒絕最後一個 `i`（保留 `hoah`） |
| 無候選時按 Space | 提示音並清空，不輸出英文 |
| 無候選時按 Enter | 提交目前英文字母 |
| `.` / `@` | `。` / `@` |

聯想可於方案選單關閉。CangNext 預設不使用個人學習字典，以維持候選次序穩定。罕用碼仍可透過真實完整字碼輸入。

## 狀態與貢獻

目前版本為 **v0.7.0 beta**。已以獨立 Rime 測試環境驗證 466 組常用三代異碼，以及錯碼處理、候選排序和廣東話聯想。詳見 [CHANGELOG](CHANGELOG.md) 和 [測試報告](docs/TESTING.md)。

歡迎在 GitHub Issues 回報錯碼、排序不理想的字、或港澳日常用字建議。請提供字、字碼、預期候選次序及小狼毫版本；毋須上傳任何私人字典或完整打字紀錄。

## English

CangNext is a Cangjie input scheme for Rime/Weasel, tuned for Hong Kong, Macau and everyday Cantonese. It prioritizes familiar Traditional Chinese characters, supports genuine CJ3 and CJ5 codes, and rejects invalid keystrokes instead of committing unintended raw letters with Space. Tested with Windows x64 and Weasel 0.17.4. Existing Rime schemas and dictionaries remain untouched by the installer.

See [installation](docs/INSTALL.md), [testing](docs/TESTING.md), and [third-party notices](THIRD_PARTY_NOTICES.md) for details.

## 授權與鳴謝

CangNext 由 **Kenny Leong** 開發，採用 [GPL-3.0](LICENSE)。特別鳴謝朱邦復先生、Rime／小狼毫、倉頡輸入法方案集成及 [粵典 words.hk](https://words.hk/faiman/analysis/) 等開源及公開資料貢獻者。第三方資料保留各自原有授權，詳見 [Third-party notices](THIRD_PARTY_NOTICES.md)。
