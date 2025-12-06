# 全臺一週農業氣象預報應用程式

這是一個利用 Python 建立的簡易資料應用程式，旨在抓取、儲存並視覺化呈現臺灣的農業氣象預報資料。

## 專案簡介

本專案透過串接中央氣象署的開放資料 API，取得未來一週的農業氣象預報。資料經過處理後，會儲存於 SQLite 資料庫中，並透過一個以 Streamlit 建構的互動式網頁介面，以地圖和圖表的方式呈現給使用者。

## 功能特色

- **自動抓取資料**：從氣象署開放資料平台獲取最新的天氣預報。
- **資料持久化**：使用 SQLite 資料庫儲存天氣資料，方便重複查詢與分析。
- **互動式地圖**：使用 Plotly 在臺灣地圖上視覺化呈現各區域的氣溫分佈。
- **趨勢圖表**：為特定地區繪製未來一週的最高溫與最低溫趨勢圖。
- **友善操作介面**：使用 Streamlit 建立，提供簡單易用的下拉式選單和資料篩選功能。

## 專案架構

```
.
├── app.py                # Streamlit 網頁應用程式主體
├── get_weather.py        # 從 API 抓取天氣資料並存成 JSON
├── json_to_sqlite.py     # 將 JSON 資料匯入 SQLite 資料庫
├── weather_data.json     # 抓取下來的原始 JSON 資料
└── weather.db            # 儲存天氣資料的 SQLite 資料庫檔案
```

- **`get_weather.py`**: 執行此腳本會向氣象署 API 發送請求，並將回傳的完整資料儲存為 `weather_data.json`。
- **`json_to_sqlite.py`**: 讀取 `weather_data.json` 的內容，解析後存入 `weather.db` 資料庫的 `weather_forecasts` 資料表中。
- **`app.py`**: 啟動一個本地網頁伺服器，讀取 `weather.db` 的資料並透過互動介面呈現。

## 環境需求

您需要安裝 Python 以及下列套件。建議將它們寫入 `requirements.txt` 檔案中，以便快速安裝。

**requirements.txt:**
```txt
streamlit
pandas
requests
plotly
```

## 如何執行

請依照以下步驟執行本專案：

**1. 安裝依賴套件**

在您的終端機中，使用 pip 安裝所有必要的函式庫：
```bash
pip install -r requirements.txt
```

**2. 抓取最新天氣資料**

執行 `get_weather.py` 來獲取最新的預報資料。這會建立或覆蓋 `weather_data.json` 檔案。
```bash
python get_weather.py
```

**3. 將資料匯入資料庫**

執行 `json_to_sqlite.py` 將抓取到的資料存入資料庫。這會建立或更新 `weather.db` 檔案。
```bash
python json_to_sqlite.py
```

**4. 啟動網頁應用程式**

執行 `app.py` 來啟動 Streamlit 應用程式。
```bash
streamlit run app.py
```

執行後，您的終-端機會顯示一個本地網址 (通常是 `http://localhost:8501`)，請在瀏覽器中開啟此網址即可看到視覺化介面。
