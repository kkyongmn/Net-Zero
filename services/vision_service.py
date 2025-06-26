import json
import requests
from common.config import AZURE_OPENAI_API_KEY, AZURE_OPENAI_API_VERSION, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT_NAME
from common.utils import encode_image_to_base64


def call_openai_vision_api(base64_image, prompt_text):
    """
    Azure OpenAI Vision API를 호출하여 이미지와 프롬프트를 보냅니다.
    """
    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_OPENAI_API_KEY,
    }

    payload = json.dumps({
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt_text
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.7,
        "top_p": 0.95,
        "max_tokens": 800
    })

    try:
        response = requests.post(
            f"{AZURE_OPENAI_ENDPOINT}/openai/deployments/{AZURE_OPENAI_DEPLOYMENT_NAME}/chat/completions?api-version={AZURE_OPENAI_API_VERSION}",
            headers=headers,
            data=payload
        )
        response.raise_for_status()  # HTTP 오류 발생 시 예외 발생
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"OpenAI API 호출 중 오류 발생: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"응답 본문: {e.response.text}")
        return None
    


# --- 2. 이미지 입력 및 AI API를 통해 구매 물품 정보 추출 ---
def get_product_info_from_image(image_path):
    """
    이미지를 AI API에 보내 구매한 물품의 이름과 무게를 추출합니다.
    """
    print(f"✨ 1단계: '{image_path}' 이미지 분석 시작...")
    base64_image = encode_image_to_base64(image_path)
    if not base64_image:
        return None, None

    prompt = """
    이 이미지는 구매한 물품의 사진입니다.
    이미지에서 물품의 정확한 '이름'과 '무게 수'를 추출해주세요.
    무게를 특정할 수 없는 경우 '1kg'로 가정해주세요.
    결과는 '상품명: [물품 이름], 무게: [무게 수]' 형식으로 정확하게 출력해주세요.
    예시1: 상품명: 로얄캐닌 골든리트리버 퍼피, 무게: 12kg
    예시2: 상품명: 궁극사료, 무게: 1kg
    """
    
    response_data = call_openai_vision_api(base64_image, prompt)

    if response_data and response_data.get("choices"):
        ai_response = response_data["choices"][0]["message"]["content"].strip()
        print(f"AI 응답: {ai_response}")

        # AI 응답 파싱
        product_name = None
        product_weight = None

        if "상품명:" in ai_response and "무게:" in ai_response:
            try:
                parts = ai_response.split(",")
                name_part = parts[0].replace("상품명:", "").strip()
                weight_part = parts[1].replace("무게:", "").strip()
                product_name = name_part
                product_weight = weight_part
            except IndexError:
                print("AI 응답 파싱 중 오류가 발생했지만, 전체 응답을 사용해봅니다.")
                # 파싱 실패 시 전체 응답을 상품명으로 시도
                product_name = ai_response
                product_weight = "1kg" # 기본값
        else:
            print("AI 응답에서 '상품명:' 또는 '무게:'를 찾을 수 없습니다. 응답 전체를 상품명으로 사용하고 무게는 1kg로 가정합니다.")
            product_name = ai_response # 응답 전체를 상품명으로 사용
            product_weight = "1kg" # 기본값

        print(f"추출된 상품명: {product_name}, 무게: {product_weight}")
        return product_name, product_weight
    else:
        print("AI로부터 유효한 응답을 받지 못했습니다.")
        return None, None