import streamlit as st
import pandas as pd
import sqlite3
import os
import plotly.express as px  # 引入繪圖庫

# ==========================================
# 1. 設定與資料讀取
# ==========================================
st.set_page_config(page_title="一週農業氣象預報", page_icon="🌦️", layout="wide")

DB_PATH = 'weather.db'

# --- 關鍵步驟：定義各地區的中心座標 (緯度, 經度) ---
# 因為氣象署給的是大範圍，我們取大概的中心點
REGION_COORDS = {
    '北部地區': {'lat': 24.95, 'lon': 121.50},   # 大約在雙北桃園
    '中部地區': {'lat': 24.15, 'lon': 120.68},   # 大約在台中
    '南部地區': {'lat': 22.99, 'lon': 120.20},   # 大約在台南高雄
    '東北部地區': {'lat': 24.60, 'lon': 121.75}, # 大約在宜蘭
    '東部地區': {'lat': 23.99, 'lon': 121.60},   # 大約在花蓮
    '東南部地區': {'lat': 22.75, 'lon': 121.10}  # 大約在台東
}

@st.cache_data
def load_data_from_db():
    if not os.path.exists(DB_PATH):
        return pd.DataFrame()

    try:
        conn = sqlite3.connect(DB_PATH)
        query = "SELECT * FROM weather_forecasts"
        df = pd.read_sql(query, conn)
        conn.close()
        
        # 欄位中文化
        df = df.rename(columns={
            'region': '地區',
            'forecast_date': '日期',
            'weather_condition': '天氣現象',
            'min_temp': '最低溫(°C)',
            'max_temp': '最高溫(°C)'
        })
        
        # --- 處理地圖座標 ---
        # 根據「地區」欄位，把對應的經緯度 map 進去
        df['lat'] = df['地區'].map(lambda x: REGION_COORDS.get(x, {}).get('lat'))
        df['lon'] = df['地區'].map(lambda x: REGION_COORDS.get(x, {}).get('lon'))
        
        return df
    except Exception as e:
        st.error(f"讀取資料庫時發生錯誤: {e}")
        return pd.DataFrame()

df = load_data_from_db()

# ==========================================
# 2. Streamlit UI 介面
# ==========================================

st.title("🌾 全臺一週農業氣象預報 (地圖版)")
st.caption("資料來源：SQLite 資料庫 (weather.db)")

if df.empty:
    st.warning("⚠️ 尚未讀取到資料！請確認資料庫是否存在。")
else:
    # 確保日期排序
    df = df.sort_values(by='日期')
    
    # --- 新增區塊：地圖視覺化 ---
    st.header("🗺️ 全臺氣溫分佈圖")
    
    # 讓使用者選擇要看哪一天的地圖
    available_dates = df['日期'].unique()
    selected_date_map = st.select_slider("請選擇要查看的地圖日期", options=available_dates)
    
    # 篩選出該日期的資料
    map_df = df[df['日期'] == selected_date_map].copy()
    
    # 處理氣溫數值，加上平均溫欄位，用來決定點的顏色
    map_df['平均溫'] = (map_df['最低溫(°C)'] + map_df['最高溫(°C)']) / 2

    # 使用 Plotly 畫地圖
    fig = px.scatter_mapbox(
        map_df,
        lat="lat",
        lon="lon",
        hover_name="地區",
        hover_data={"地區": False, "lat": False, "lon": False, "天氣現象": True, "最低溫(°C)": True, "最高溫(°C)": True},
        color="平均溫",  # 點的顏色根據平均溫變化
        size="最高溫(°C)", # 點的大小根據最高溫 (可選)
        color_continuous_scale=px.colors.diverging.RdYlBu_r, # 顏色：紅(熱)-黃-藍(冷)
        size_max=25, # 點的大小上限
        zoom=6.5,    # 地圖縮放比例
        center={"lat": 23.7, "lon": 121.0}, # 台灣中心點
        mapbox_style="open-street-map", # 使用免費的 OSM 地圖底圖
        title=f"{selected_date_map} 全臺氣象概況"
    )
    
    # 調整地圖邊界與版面
    fig.update_layout(margin={"r":0,"t":40,"l":0,"b":0})
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---") # 分隔線

    # --- 原有的詳細查詢區塊 ---
    
    col_layout = st.columns([1, 2]) # 調整比例，左邊選單窄一點，右邊圖表寬一點
    
    with col_layout[0]:
        st.subheader("🔍 詳細查詢")
        region_list = df['地區'].unique()
        selected_region = st.selectbox("請選擇地區", region_list)
        
        # 顯示該地區明日預報
        filtered_df = df[df['地區'] == selected_region]
        if not filtered_df.empty:
            tmr = filtered_df.iloc[0]
            st.info(f"📅 **{tmr['日期']}**\n\n🌤️ {tmr['天氣現象']}\n\n🌡️ {tmr['最低溫(°C)']} ~ {tmr['最高溫(°C)']} °C")

    with col_layout[1]:
        st.subheader(f"📈 {selected_region} 一週溫度趨勢")
        if not filtered_df.empty:
            chart_data = filtered_df.set_index('日期')[['最低溫(°C)', '最高溫(°C)']]
            st.line_chart(chart_data, color=["#00B4D8", "#FF4B4B"])

    # 詳細表格 (放在最下面)
    with st.expander("查看詳細數據表格"):
        st.dataframe(filtered_df, use_container_width=True)