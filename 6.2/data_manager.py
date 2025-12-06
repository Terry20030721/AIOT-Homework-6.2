import csv
import os

class DataManager:
    def __init__(self, filename):
        self.filename = filename
        self.headers = ['電影名稱', '電影圖片 URL', '評分', '類型']

    def save_to_csv(self, data_list):
        """
        將資料列表儲存為 CSV 檔案
        :param data_list: 包含字典的列表，每個字典是一部電影的資訊
        """
        # 檢查檔案是否存在，決定是否要寫入標頭 (Header)
        file_exists = os.path.isfile(self.filename)

        try:
            with open(self.filename, mode='a', encoding='utf-8-sig', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=self.headers)

                # 如果是新檔案，先寫入標題列
                if not file_exists:
                    writer.writeheader()

                # 寫入資料
                writer.writerows(data_list)
                print(f"成功寫入 {len(data_list)} 筆資料到 {self.filename}")
        except Exception as e:
            print(f"寫入檔案時發生錯誤: {e}")