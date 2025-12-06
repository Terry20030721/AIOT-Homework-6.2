import requests
import pandas as pd
import json

url = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi/F-A0010-001?Authorization=CWA-56B44117-F2DF-4F21-A226-34A0477AA349&downloadType=WEB&format=JSON"

def parse_agri_forecast(url):
    try:
        response = requests.get(url)
        data = response.json()

        # Save the raw JSON data
        with open('weather_data.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print("已將原始 JSON 資料儲存至 weather_data.json")

        # 1. 直接定位到資料所在的層級 (根據您提供的 JSON 結構)
        # 路徑：resources -> resource -> data -> agrWeatherForecasts
        try:
            core_data = data['cwaopendata']['resources']['resource']['data']['agrWeatherForecasts']
            locations = core_data['weatherForecasts']['location']
            
            # 額外抓取：整體天氣概況 (文字敘述)
            profile_text = core_data.get('weatherProfile', '無概況資料')
            print(f"【一週天氣概況】\n{profile_text}\n{'='*50}")

        except KeyError:
            print("無法找到預期的資料路徑，請檢查 API 回傳結構。")
            return

        parsed_list = []

        # 2. 遍歷每一個地區 (北部、中部、南部...)
        for loc in locations:
            loc_name = loc['locationName']
            elements = loc['weatherElements']
            
            # 取得各項目的 daily 列表
            # 這裡假設 Wx, MaxT, MinT 的 daily 長度是一樣的
            wx_list = elements['Wx']['daily']
            maxt_list = elements['MaxT']['daily']
            mint_list = elements['MinT']['daily']

            # 3. 遍歷每一天 (Zip 把三個列表綁在一起處理)
            for i in range(len(wx_list)):
                date = wx_list[i]['dataDate']
                weather_desc = wx_list[i]['weather']
                max_temp = maxt_list[i]['temperature']
                min_temp = mint_list[i]['temperature']

                # 整理成一筆資料
                parsed_list.append({
                    "地區": loc_name,
                    "日期": date,
                    "天氣現象": weather_desc,
                    "最低溫(°C)": min_temp,
                    "最高溫(°C)": max_temp
                })

        # 4. 轉成 DataFrame 並顯示
        df = pd.DataFrame(parsed_list)
        
        # 設定顯示格式
        pd.set_option('display.max_rows', None)     # 顯示所有行
        pd.set_option('display.max_columns', None)  # 顯示所有欄
        pd.set_option('display.width', 1000)        # 避免換行
        
        print(df)
        
        # 存檔 (選擇性)
        # df.to_csv('agri_weather_detail.csv', index=False, encoding='utf-8-sig')
        # print("\n已存檔至 agri_weather_detail.csv")

    except Exception as e:
        print(f"發生錯誤: {e}")

# 執行程式
parse_agri_forecast(url)