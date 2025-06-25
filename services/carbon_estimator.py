from openai import AzureOpenAI
import re
from common.config import (
    AZURE_SEARCH_INDEX,
    AZURE_SEARCH_KEY,
    AZURE_COGNITIVE_SEARCH_END_POINT,
    AZURE_OPENAI_API_KEY, 
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_API_VERSION,
    AZURE_OPENAI_DEPLOYMENT_MODEL,
    AZURE_SEARCH_FOOD_KEY,
AZURE_SEARCH_FOOD_ENDPOINT,
AZURE_SEARCH_FOOD_INDEX
)

client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
)






def get_carbon_footprint(product_name: str,product_weight: float):
    prompt=f"""
    '{product_name}'에 대한 영양 성분 정보를 출력해주세요.
    출력양식은 다음과 같습니다 (조단백질:[값]%, 조지방[값]%)
    만약 유사한 제품명이 여러개일시 그 중 조단백질 비율이 가장 높은 것의 정보만을 출력합니다 
    출력 예시
    조단백질: 16% 조지방: 1%
    조단백질: 5% 조지방: 6%
    조단백질: 3% 조지방: 2% 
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
                "endpoint": AZURE_SEARCH_FOOD_ENDPOINT,
                "index_name":AZURE_SEARCH_FOOD_INDEX,
                "semantic_configuration": "default",
                "query_type": "semantic",
                "fields_mapping": {},
                "in_scope": True,
                "filter": None,
                "strictness": 2,
                "top_n_documents": 5,
                "authentication": {
                "type": "api_key",
                "key":  AZURE_SEARCH_FOOD_KEY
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

        print(ai_response)
        print("단백질",protein_match,"지방",fat_match)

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
            
            final_response = Ai_calculate_emissions(protein_weight,fat_weight,weight_kg)
            return final_response
        
    else:
        
        print("탄소 발자국 계산을 위한 AI 응답을 받지 못했습니다.")
        return None
    


def Ai_calculate_emissions(protein_kg: float, fat_kg: float, weight_kg: float):
    prompt = f"""
    당신은 탄소 발자국 계산 전문가입니다.
    아래는 반려동물 사료에 포함된 실제 영양 성분 무게입니다:
    
    - 조단백질: {protein_kg:.3f} kg
    - 조지방: {fat_kg:.3f} kg
    - 총 제품 무게: {weight_kg:.3f} kg

    다음 조건을 바탕으로 총 탄소 배출량을 계산해주세요.

    조단백질 1kg이 배출하는 탄소 배출량 : 3,
    조지방 1kg이 배출하는 탄소배출량: 55,

    탄소 배출량 계산 공식:
    탄소배출량(kg CO2e) = 조단백질 kg * 3 + 조지방 kg * 55 

    결과는 다음 형식으로만 출력해주세요:
    '예상 탄소 배출량: [계산된 값] kg CO2e'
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
                "index_name":AZURE_SEARCH_INDEX,
                "semantic_configuration": "default",
                "query_type": "semantic",
                "fields_mapping": {},
                "in_scope": True,
                "filter": None,
                "strictness": 2,
                "top_n_documents": 5,
                "authentication": {
                "type": "api_key",
                "key":  AZURE_SEARCH_KEY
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