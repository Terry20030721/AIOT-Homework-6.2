import requests
from bs4 import BeautifulSoup
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry # 這是 requests 底層的重試工具
from data_manager import DataManager

class MovieScraper:
    def __init__(self, base_url, total_pages):
        self.base_url = base_url
        self.total_pages = total_pages
        self.data_manager = DataManager("movies.csv")
        
        # --- 新增：建立一個具有重試功能的 Session ---
        self.session = requests.Session()
        
        # 設定重試策略
        retries = Retry(
            total=5,                # 改為重試 5 次
            backoff_factor=2,       # 每次重試等待時間拉長 (2秒, 4秒, 8秒...)
            status_forcelist=[500, 502, 503, 504], # 遇到這些伺服器錯誤代碼也會重試
            # 這裡很重要：針對這種讀取不完全的錯誤進行重試
            allowed_methods=["GET"] 
        )
        
        # 將重試策略掛載到 http 和 https
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        # ------------------------------------------

    def get_html(self, url):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Connection': 'close'  # <--- 關鍵！告訴伺服器用完就關閉連線
            }
            
            # 使用 stream=True 進行串流下載，並將 timeout 拉長
            with self.session.get(url, headers=headers, timeout=30, stream=True) as response:
                # 檢查狀態碼，如果不是 200，就引發異常，讓重試機制處理
                response.raise_for_status()
                
                # 逐塊讀取內容
                content = b""
                for chunk in response.iter_content(chunk_size=8192): # 8KB per chunk
                    content += chunk
                
                # 解碼並返回 HTML
                return content.decode('utf-8')

        except Exception as e:
            # 這個錯誤會被 Retry 機制捕捉並重試，只有在所有重試都失敗後才會印出
            print(f"請求發生錯誤 (已重試多次): {e}")
            return None

    # ... (parse_page 和 run 方法保持不變) ...
    def parse_page(self, html):
        # (這裡複製原本的 parse_page 程式碼即可)
        soup = BeautifulSoup(html, 'html.parser')
        movies = []
        items = soup.find_all('div', class_='el-card__body')

        for item in items:
            try:
                name_tag = item.find('h2')
                name = name_tag.text.strip() if name_tag else "未知名稱"

                img_tag = item.find('img', class_='cover')
                if img_tag:
                    img_url = img_tag.get('src')
                else:
                    img_url = "無圖片"

                score_tag = item.find(class_='score')
                score = score_tag.text.strip() if score_tag else "無評分"

                categories = []
                cat_container = item.find_all('button', class_='el-button--mini')
                for btn in cat_container:
                    text = btn.text.strip()
                    if text: 
                        categories.append(text)
                category_str = ", ".join(categories) if categories else "無類型"

                movie_data = {
                    '電影名稱': name,
                    '電影圖片 URL': img_url,
                    '評分': score,
                    '類型': category_str
                }
                movies.append(movie_data)

            except AttributeError as e:
                print(f"解析單一電影時發生錯誤: {e}")
                continue
        return movies

    def run(self):
        print(f"開始爬取 {self.total_pages} 頁資料...")
        for page in range(1, self.total_pages + 1):
            print(f"正在爬取第 {page} 頁...")
            url = f"{self.base_url}/page/{page}"
            html = self.get_html(url)
            if html:
                movies = self.parse_page(html)
                if movies:
                    self.data_manager.save_to_csv(movies)
                else:
                    print(f"第 {page} 頁未找到電影資料")
            # 這裡的 sleep 是頁與頁之間的禮貌性等待
            time.sleep(1)
        print("爬蟲任務結束！")

if __name__ == "__main__":
    target_url = "https://ssr1.scrape.center"
    scraper = MovieScraper(base_url=target_url, total_pages=10)
    scraper.run()