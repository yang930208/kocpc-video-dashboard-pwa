# 電腦王阿達影片數據分析儀表板（PWA）

把 Muse Space「電腦王阿達影片數據分析儀表板」打包成的 Progressive Web App（PWA），
放在 GitHub 做版本管理，並以 GitHub Pages 提供固定連結。

## 固定連結

```text
https://yang930208.github.io/kocpc-video-dashboard-pwa/
```

Repository：

```text
https://github.com/yang930208/kocpc-video-dashboard-pwa
```

## 資料範圍

- 來源頻道：電腦王阿達 `@kocpc`
- 內容：全部時間 AI 主題長影片前 50 名的觀看、讚數、留言與片長分析
- 資料快照：每日約 13:01（Asia/Taipei）更新，50 筆；讚數因 YouTube 機器人檢查未取得的影片留空顯示、不計入總讚數與互動率，留空筆數以當日回報為準
- 每日約 13:01（Asia/Taipei）CSV 排程更新後，會自動把新快照同步到這裡：
  更新 `data/kocpc_ai_videos.csv`、執行 `python3 tools/update_data.py --date YYYY-MM-DD`
  重新內嵌資料，再 push `index.html` 與 CSV 到 `main`，
  GitHub Pages（Deploy from a branch：`main` / root）隨即重新部署到同一個固定連結。
  手動更新時照同樣步驟即可；資料-only 更新不需提高 `sw.js` 的 `CACHE_NAME`（頁面導覽為 network-first）。

## 安裝成 App

- Android / Chrome：開啟固定連結，點頁面右下角「安裝 App」，
  或瀏覽器選單的「安裝應用程式」。
- iPhone / Safari：開啟固定連結，點分享按鈕，選「加入主畫面」。
- 桌面 Chrome / Edge：開啟固定連結，點網址列右側的安裝圖示。

安裝後可離線開啟最後一次載入的儀表板內容（service worker 快取）。

## 專案結構

```text
index.html              儀表板本體（資料內嵌，含 PWA 安裝按鈕與 service worker 註冊）
data/kocpc_ai_videos.csv 資料快照來源 CSV（50 筆，依觀看數降冪）
manifest.webmanifest    PWA manifest（名稱、圖示、顯示模式）
sw.js                   Service worker（離線快取；改版時提高 CACHE_NAME）
icons/icon.svg          圖示來源
tools/generate_icons.py 以 Python 標準函式庫產生 PNG 圖示（192 / 512 / maskable）
tools/update_data.py    把 data/ 的 CSV 重新內嵌進 index.html（留空不猜）
.nojekyll              讓 GitHub Pages 直接發布靜態檔案（不跑 Jekyll）
```

部署方式：GitHub Pages 的「Deploy from a branch」，來源為 `main` 分支 root。
（原規劃的 Actions workflow 因 Muse GitHub App 無 Workflows 權限無法 push，改用 branch 部署；
push 到 `main` 後 Pages 會自動更新，效果相同。）
PWA 圖示使用 `icons/icon.svg`（manifest `sizes: any`），iOS 主畫面圖示以 data URI 內嵌於 `index.html`。
PNG 圖示是本機建置產物，不進版控；本機預覽前可執行 `python3 tools/generate_icons.py` 產生。

## 本機預覽

```bash
python3 tools/generate_icons.py
python3 -m http.server 8000
# 開啟 http://localhost:8000/
```

Service worker 需要 HTTPS 或 localhost 才能註冊。
