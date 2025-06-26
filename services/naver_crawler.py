from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import requests
from PIL import Image
from io import BytesIO
import base64
import os
import time

def get_first_product_url(product_name):
    base_url = "https://search.shopping.naver.com/ns/search?query="  
    encoded_query = requests.utils.quote(product_name)
    search_url = f"{base_url}{encoded_query}&originalQuerySearch=true"
    
    
    options = Options()
    #options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36")
    
    
    
    try:
        driver.get(search_url)
        print("처음 링크", search_url)

        # 1️⃣ 첫 번째 상품 링크 클릭
        
        WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div[id="composite-card-list"] a'))
            )
        product_link = driver.find_element(By.CSS_SELECTOR, 'div[id="composite-card-list"] a')
        href = product_link.get_attribute("href")
        print("🔗 첫 번째 상품 링크:", href)
        return href
    except Exception as e:
            print("[❌ Waiting Error] 첫 번째 상품 링크 요소 탐지 실패:", type(e).__name__, str(e))
            driver.quit()
            return None
    
    finally:
         driver.quit()

        
 
        





def crawl_naver_shopping(product_name):
        product_name = "강아지 사료"
        href = get_first_product_url(product_name)
        if not href:
             print("상품을 링크를 가져오지 못함")
             return None
        
        time.sleep(1)
        
       
        
        options = Options()
        #options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36")

        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
 
  
        try:
            driver.get(href)
                #product_link.click()
                
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'img'))
            )
            img_elements = driver.find_elements(By.CSS_SELECTOR, 'img')
            largest_img = None
            max_area = 0

            for img in img_elements:
                src = img.get_attribute('src')
                if not src or 'http' not in src or 'data:image' in src:
                    continue
                try:
                    img_response = requests.get(src, timeout=5)
                    img_data = BytesIO(img_response.content)
                    with Image.open(img_data) as image:
                        width, height = image.size
                        area = width * height

                        print(area)

                        if area >= max_area:
                            largest_img = image.copy()
                            max_area = area
                except Exception as e:
                    continue



            if largest_img:
                # [✅ 테스트용 이미지 저장]
                save_dir = r"C:\Users\USER\Desktop\해커톤 AI 개발 실험\imgsave"
                os.makedirs(save_dir, exist_ok=True)  # 폴더가 없으면 자동 생성

                # 파일 전체 경로
                test_save_path = os.path.join(save_dir, f"test_output_{product_name}.jpg")
                largest_img.save(test_save_path)
                print(f"🖼️ 테스트용 이미지 저장 완료: {test_save_path}")
                buf = BytesIO()
                largest_img.save(buf, format="JPEG")
                return base64.b64encode(buf.getvalue()).decode("utf-8")
            return None
            
        except Exception as e: 
            print("[Crawling Error]", type(e).__name__, str(e))
            return None
        finally: 
            driver.quit()


    

