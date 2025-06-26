import azure.functions as func
import logging
import json
import os
import requests # 이 라이브러리가 필요합니다.

# Function App 인스턴스 생성
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# --- 환경 변수 설정 ---
# 로컬 개발 시에는 local.settings.json 파일에 이 값들을 추가하세요.
# "PREDICTION_URL": "YOUR_CUSTOM_VISION_URL",
# "PREDICTION_KEY": "YOUR_CUSTOM_VISION_PREDICTION_KEY"
# Azure에 배포한 후에는 Function App의 '구성(Configuration)' 메뉴에서 설정합니다.
PREDICTION_URL = os.environ.get("PREDICTION_URL")
PREDICTION_KEY = os.environ.get("PREDICTION_KEY")

def calculate_avoided_emissions(tag_name, probability):
    # ... 함수 내용 ...
    CARBON_UNATTENDED_WASTE = 80.0
    CARBON_ECO_BAG_ACTION = 10.0
    avoided_emission = 0.0
    if tag_name == 'YesPoop':
        basic_avoided_emission = CARBON_UNATTENDED_WASTE - CARBON_ECO_BAG_ACTION
        avoided_emission = basic_avoided_emission * probability
    return avoided_emission


@app.route(route="PETZERO_MODEL", methods=["POST"]) # POST 요청만 받도록 명시

def AnalyzePoopBag(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    # 0. 환경 변수 체크
    if not PREDICTION_URL or not PREDICTION_KEY:
        logging.error("Custom Vision URL/KEY is not set in environment variables.")
        return func.HttpResponse("Server configuration error.", status_code=500)

    # 1. 앱에서 보낸 이미지 데이터 받기
    try:
        image_data = req.get_body()
        if not image_data:
            return func.HttpResponse(
                "Please pass an image in the request body",
                status_code=400
            )
    except Exception as e:
        logging.error(f"Error reading request body: {e}")
        return func.HttpResponse("Invalid request body.", status_code=400)

    # 2. Custom Vision API로 이미지 보내고 결과 받기
    headers = {
        'Prediction-Key': PREDICTION_KEY,
        'Content-Type': 'application/octet-stream'
    }
    try: 
        response = requests.post(PREDICTION_URL, headers=headers, data=image_data)
        response.raise_for_status() # 200번대 응답이 아니면 예외 발생
        results = response.json()
    except requests.exceptions.RequestException as e:
        logging.error(f"Error calling Custom Vision API: {e}")
        return func.HttpResponse("Failed to analyze image.", status_code=500)

    # 3. 결과 분석해서 점수 매기기
    if not results or 'predictions' not in results or not results['predictions']:
        return func.HttpResponse("Could not get a prediction from the model.", status_code=500)
        
    best_prediction = results['predictions'][0]
    tag_name = best_prediction['tagName']
    probability = best_prediction['probability']

    score = 0
    message = ""
    avoided_emissions = 0.0


    logging.info(f"Prediction: {tag_name}, Probability: {probability}")

    # 신뢰도가 70% 이상일 때만 유효한 것으로 판단 (이 수치는 테스트하며 조절)
    if probability > 0.7:
        if tag_name == 'YesPoop':
            score = 10
            message = "친환경 봉투 인증 완료! (+10점)"
            # 탄소 회피량 계산
            avoided_emissions = calculate_avoided_emissions(tag_name, probability)
        
            # 메시지에 회피량 정보 추가
            message += f"\n약 {avoided_emissions:.1f}g의 탄소 배출을 막았습니다!"
        # elif tag_name == 'normal_bag':
        #     score = 5
        #     message = "일반 봉투 인증 완료! (+5점)"
        else: # not_a_bag
            score = 0
            message = "배변 봉투가 아닌 것 같아요. 다시 시도해주세요."
            avoided_emissions = 0.0

    else:
        score = 0
        message = "인식에 실패했어요. 좀 더 선명한 사진으로 다시 찍어주세요."

    # 4. 앱(클라이언트)에게 결과를 JSON 형태로 돌려주기
    result_json = {
        "score": score,
        "message": message,
        "tagName": tag_name,
        "probability": probability,
        "avoided_emissions_gram": round(avoided_emissions, 2)
    }

    return func.HttpResponse(
        json.dumps(result_json, ensure_ascii=False),
        mimetype="application/json",
        status_code=200
    )