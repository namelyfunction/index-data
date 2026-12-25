# 指數每日資料庫

每天自動抓 WCI、BDI、DDR5、SCFI、CCFI 存進 `data.csv`，供本機指數追蹤程式讀取。

## 設定（只做一次）
1. 把這個資料夾所有檔案上傳到公開 repo（包含 `.github/workflows/daily.yml`，路徑不能改）
2. repo → Settings → Actions → General → Workflow permissions → 選 **Read and write permissions** → Save
3. repo → Actions 分頁 → daily-index-data → Run workflow，先手動跑一次確認成功
4. 之後每天台灣時間 18:30 自動執行；失敗 GitHub 會寄信給 repo 主人

## 程式連接
把 `https://raw.githubusercontent.com/<你的帳號>/<repo>/main/data.csv`
貼進指數追蹤程式資料夾的 `github_data_url.txt`，按「更新」就會自動合併。
