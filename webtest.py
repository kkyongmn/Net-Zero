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
    
        href = get_first_product_url(product_name)
        if not href:
             print("상품을 링크를 가져오지 못함")
             return None
        
        time.sleep(3)
        
       
        
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36")

        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


        try:
              a =1
        except:
              


    

