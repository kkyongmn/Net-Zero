from openai import AzureOpenAI
import re
from common.config import (
    AZURE_OPENAI_API_KEY, 
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_API_VERSION,
    AZURE_OPENAI_DEPLOYMENT_MODEL,
    AZURE_OPENAI_AI_CARBON_INDEX,
    AZURE_OPENAI_AI_SEARCH_KEY,
    AZURE_COGNITIVE_SEARCH_END_POINT,
    AZURE_OPENAI_AI_FOOD_INDEX,
)

client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
)






def get_carbon_footprint(product_name: str,product_weight: float):
    prompt=f"""
    '{product_name}'에 대한 영양 성분 정보와 주원료를 출력해주세요.
    출력양식은 다음과 같습니다 (조단백질:[값]%, 조지방[값]%, 주원료: 닭고기,소고기,양고기)
    만약 유사한 제품명이 여러개일시 그 중 조단백질 비율이 가장 높은 것의 정보만을 출력합니다 
    출력 예시
    조단백질: 16% 조지방: 1% 주원료: 닭고기, 연어
    조단백질: 5% 조지방: 6% 주원료: 소고기,양고기
    조단백질: 3% 조지방: 2% 주원료: 곡물,고구마
    위의 출력 형식을 꼭 지켜서 출력해줘 조단백질, 조지방, 주원료와 그 이름의 해당하는 값 사이에는 : 기호만 있어야해
    """
    
    

    response_data = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT_MODEL,  # or your deployment name
        messages=[
            {"role": "system", "content": "당신은 친환경 반려동물 사료 분석 전문가입니다."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_tokens=500,
        extra_body={
        "data_sources": [
            {
            "type": "azure_search",
            "parameters": {
                "endpoint": AZURE_COGNITIVE_SEARCH_END_POINT,
                "index_name":AZURE_OPENAI_AI_FOOD_INDEX,
                "semantic_configuration": "default",
                "query_type": "semantic",
                "fields_mapping": {},
                "in_scope": True,
                "filter": None,
                "strictness": 2,
                "top_n_documents": 5,
                "authentication": {
                "type": "api_key",
                "key":  AZURE_OPENAI_AI_SEARCH_KEY
                }
            }
            }
        ]
        }
    )

    
    

    if response_data and response_data.choices:
        ai_response = response_data.choices[0].message.content.strip()        
        # 정규식을 이용하여 조단백질과 조지방 추출
        protein_match = re.search(r'조단백질[:：]?\s*([\d.]+)\s*%', ai_response)
        fat_match = re.search(r'조지방[:]?\s*([\d.]+)\s*%', ai_response)

        #주원료를 따로 재료롤 저장
        ingredients_match = re.search(r"주원료:\s*(.+)", ai_response)
        ingredients = [i.strip() for i in ingredients_match.group(1).split(",")] if ingredients_match else []


        print(ai_response)
        print("단백질",protein_match,"지방",fat_match,"주원료",ingredients)

        if protein_match and fat_match:
            protein_percent = float(protein_match.group(1))  # 예: 22.5
            fat_percent = float(fat_match.group(1))          # 예: 8.0
            
            numbers_only = re.search(r'\d+(\.\d+)?', product_weight)
            
            weight_kg = float(numbers_only.group())               # 예: 4.0

            # 단백질과 지방의 실제 무게 계산
            protein_weight = weight_kg * (protein_percent / 100)
            fat_weight = weight_kg * (fat_percent / 100)

            print(f"조단백질: {protein_percent}%, 실제 단백질: {protein_weight}kg")
            print(f"조지방: {fat_percent}%, 실제 지방: {fat_weight}kg")
            print(f"제품 총 중량: {weight_kg}kg")
            


            final_response = Ai_calculate_emissions(protein_weight,fat_weight,weight_kg,ingredients)
            return final_response
        
    else:
        
        print("탄소 발자국 계산을 위한 AI 응답을 받지 못했습니다.")
        return None
    


def Ai_calculate_emissions(protein_kg: float, fat_kg: float, weight_kg: float,ingredients: list):
    prompt = f"""
    당신은 탄소 발자국 계산 전문가입니다.
    아래는 반려동물 사료에 포함된 실제 영양 성분 무게입니다:
    
    - 조단백질: {protein_kg:.3f} kg
    - 조지방: {fat_kg:.3f} kg
    - 주원료: {', '.join(ingredients)}

    다음 조건을 바탕으로 총 탄소 배출량을 계산해주세요.

    1. 주원료를 기준으로 고기인지 식물인지 분류를 합니다
    예시) 닭고기,소고기,연어 : 고기
    예시) 곡물, 고구마, 감자: 식물

    만약 고기와 식물이 혼합되어 있다면, 주원료를 식물로 간주합니다.

    2.
    외부 인덱스 값을 기준으로
    주원료가 고기일시 동물성 단백질, 동물성 지방의 평균값을 사용합니다.
    주원료가 식물일시 식물성 단백질, 식물성 지방의 평균값을 사용합니다.

    3. 
    2번에서 구한 값과 입력으로 주어지는 값을 기준으로 탄소 배출량을 계산합니다.
    탄소 배출량 계산 공식:
    탄소배출량(kg CO2e) = 조단백질 kg * ( (동물성, 식물성) 단백질의 탄소 배출량) + 조지방 kg * ( (동물성, 식물성) 지방의 탄소 배출량) 
    예상 탄소 배출량 = [탄소배출량 계산값]
    
    4. 만약 탄소 배출량을 찾을 수 없다면 단백질의 탄소 배출량: 3kg CO2e, 지방의 탄소 배출량: 6kg CO2e로 가정합니다.
    
    5. 조단백질kg과 조지방의 kg 값 중 큰 값을 출력합니다 
    
    결과는 다음 형식으로만 출력해주세요:
    예제 출력1: '예상 탄소 배출량: 30 kg CO2e, 조단백질의 양을 줄여보세요!'
    예제 출력2: '예상 탄소 배출량: 15 kg CO2e, 조지방의 양을 줄여보세요!'
    """

    #print(prompt)

    response_data = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT_MODEL,  # or your deployment name
        messages=[
            {"role": "system", "content": "당신은 친환경 반려동물 사료 분석 전문가입니다."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_tokens=500,
        extra_body={
        "data_sources": [
            {
            "type": "azure_search",
            "parameters": {
                "endpoint": AZURE_COGNITIVE_SEARCH_END_POINT,
                "index_name":AZURE_OPENAI_AI_CARBON_INDEX,
                "semantic_configuration": "default",
                "query_type": "semantic",
                "fields_mapping": {},
                "in_scope": True,
                "filter": None,
                "strictness": 2,
                "top_n_documents": 5,
                "authentication": {
                "type": "api_key",
                "key": AZURE_OPENAI_AI_SEARCH_KEY
                }
            }
            }
        ]
        }
    )
    if response_data and response_data.choices:
        ai_response = response_data.choices[0].message.content.strip()
        print(f"AI 응답 (탄소 배출량): {ai_response}")

        if "예상 탄소 배출량:" in ai_response:
            return ai_response
        else:
            print("AI 응답에 예상 탄소 배출량이 포함되어 있지 않습니다.")
            return None
    else:
        print("AI로부터 탄소 배출량 응답을 받지 못했습니다.")
        return None
