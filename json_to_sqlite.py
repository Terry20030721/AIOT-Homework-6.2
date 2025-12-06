import json
import sqlite3

def create_database_and_insert_data(json_path='weather_data.json', db_path='weather.db'):
    """
    從 JSON 檔案讀取天氣資料，並將其存入 SQLite 資料庫。
    """
    # 1. 讀取 JSON 檔案
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"錯誤: 找不到 JSON 檔案 '{json_path}'。請先執行 get_weather.py。")
        return

    # 2. 連接到 SQLite 資料庫 (如果不存在，則會自動建立)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 3. 建立資料表 (如果它還不存在的話)
    # 使用 IF NOT EXISTS 避免每次執行都嘗試重新建立
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weather_forecasts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            region TEXT NOT NULL,
            forecast_date TEXT NOT NULL,
            weather_condition TEXT,
            min_temp INTEGER,
            max_temp INTEGER,
            UNIQUE(region, forecast_date)
        )
    ''')

    # 4. 解析 JSON 並準備插入資料
    try:
        locations = data['cwaopendata']['resources']['resource']['data']['agrWeatherForecasts']['weatherForecasts']['location']
        
        for loc in locations:
            loc_name = loc['locationName']
            wx_list = loc['weatherElements']['Wx']['daily']
            maxt_list = loc['weatherElements']['MaxT']['daily']
            mint_list = loc['weatherElements']['MinT']['daily']

            for i in range(len(wx_list)):
                date = wx_list[i]['dataDate']
                weather_desc = wx_list[i]['weather']
                max_temp = maxt_list[i]['temperature']
                min_temp = mint_list[i]['temperature']
                
                # 5. 插入資料
                # 使用 ON CONFLICT DO NOTHING 避免因 UNIQUE 限制而插入重複資料時出錯
                cursor.execute('''
                    INSERT INTO weather_forecasts (region, forecast_date, weather_condition, min_temp, max_temp)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(region, forecast_date) DO NOTHING
                ''', (loc_name, date, weather_desc, min_temp, max_temp))

    except KeyError:
        print("錯誤: JSON 結構不符合預期，無法解析資料。")
        conn.close()
        return

    # 6. 提交變更並關閉連線
    conn.commit()
    conn.close()

    print(f"資料已成功匯入到 '{db_path}' 的 'weather_forecasts' 資料表中。")

# 執行主函數
if __name__ == '__main__':
    create_database_and_insert_data()
