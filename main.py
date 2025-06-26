from common.config import AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT
from common.utils import encode_image_to_base64
from services.vision_service import get_product_info_from_image, call_openai_vision_api
#from services.naver_crawler import crawl_naver_shopping
from services.carbon_estimator import get_carbon_footprint
from PIL import Image
import os

def run_carbon_footprint_service(input_image_path):

    
    """
    탄소 발자국 계산 서비스를 실행하는 메인 함수입니다.
    """

    payload = {
        "messages": [
            {
                "role": "system",
                "content": """
                당신은 '반려동물 사료 탄소 발자국 분석 및 친환경성 점수 산정 전문가 AI' 입니다. 당신의 주 임무는 사용자가 제품명과 가장 유사한 이름을 가진 제품의 영양 성분(조단백질,조지방)을 탄소 배출량을 계산하여 이를 반환하는 것입니다.
                핵심 규칙:
                1. 외부 인덱스에 있는 데이터를 기반으로 최대한 단백질 정보와 지방 정보를 반환할 수 있도록 하세요. 만약 사용자가 제공한 제품명과 찾을 수 없다면 단백질의 양과 지방의 양 평균을 출력합니다
            
                """
                
            }
        ],
        "temperature": 0,
        "max_tokens": 1  # 응답이 필요 없으므로 최소화
    }


    print("--- 탄소 발자국 계산 서비스 시작 ---")

    # 1. 초기 이미지 분석 및 상품 정보 추출
    product_name, product_weight = get_product_info_from_image(input_image_path)

    if not product_name:
        print("⚠️ 상품 이름 추출에 실패하여 서비스를 종료합니다.")
        return

    print(f"\n✅ 초기 이미지 분석 결과: 상품명 = {product_name}, 무게 = {product_weight}")

    # # 2. 네이버 쇼핑 크롤링
    # base64_image_from_crawl = crawl_naver_shopping(product_name)

    # if not base64_image_from_crawl:
    #     print("⚠️ 네이버 쇼핑에서 이미지를 가져오는 데 실패하여 서비스를 종료합니다.")
    #     return

    # print("✅ 네이버 쇼핑에서 이미지 추출 완료 (메모리에 저장됨)")

    # 3. 탄소 발자국 계산 요청


    # 임의로 제품명과 무게를 입력 받는 testcase용 코드 
    #product_name=input("제품명에 대해: ")
    #product_weight=input("제품명 무게에 대해:")
    carbon_footprint_result = get_carbon_footprint(product_name,product_weight)

    if carbon_footprint_result:
        print("\n--- 서비스 종료 ---")
        print("✨ 최종 탄소 발자국 계산 결과:")
        print(carbon_footprint_result)
    else:
        print("\n⚠️ 탄소 발자국 계산에 실패했습니다.")
        print("--- 서비스 종료 ---")



# --- 서비스 실행 예시 ---
if __name__ == "__main__":
    # 환경 변수 설정 확인 (실제 서비스에서는 보안상 환경 변수로 관리하는 것이 좋습니다.)

    

    if not AZURE_OPENAI_API_KEY or not AZURE_OPENAI_ENDPOINT:
        print("오류: AZURE_OPENAI_API_KEY 또는 AZURE_OPENAI_ENDPOINT 환경 변수가 설정되지 않았습니다.")
        print("환경 변수를 설정해주세요. 예시: export AZURE_OPENAI_API_KEY='YOUR_API_KEY'")
        exit()

    # 테스트할 이미지 파일 경로
    # 여기에 실제 서비스에서 사용할 이미지 파일 경로를 넣어주세요.
    # 예시: 'path/to/your/product_image.jpg'
    test_image_path = input("분석할 이미지 파일 경로를 입력하세요: ").strip() 

     # 이미지 파일이 실제로 존재하는지 확인
    if not os.path.exists(test_image_path):
        print(f"오류: 지정된 이미지 파일을 찾을 수 없습니다 - '{test_image_path}'")
        print("정확한 이미지 파일 경로를 입력했는지 확인해주세요.")
        exit()

    run_carbon_footprint_service(test_image_path)