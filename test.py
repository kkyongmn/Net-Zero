import os
from openai import AzureOpenAI

# --- Azure OpenAI 서비스 설정 ---
# 이 값들은 Azure Portal에서 배포한 Azure OpenAI 리소스 정보에 맞춰 설정해야 합니다.
# os.getenv()를 사용하여 환경 변수에서 값을 가져오는 것을 권장합니다.

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "https://wjm9765-9917-resource.cognitiveservices.azure.com/")
model_name = "gpt-4o" # 사용하려는 모델 이름 (예: "gpt-4o", "gpt-35-turbo")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o") # Azure에서 배포한 모델의 배포 이름

# API 키 설정
# 직접 입력하는 대신 환경 변수 'AZURE_OPENAI_API_KEY'를 사용하는 것이 가장 안전합니다.
# 만약 환경 변수가 설정되어 있지 않다면, 사용자에게 입력 요청
try:
    subscription_key = os.environ['FWATzYcIGY2JiuG6Zk4Dw41GXiKOISSmouGaRO3SJiK0OtKce51sJQQJ99BFACHYHv6XJ3w3AAAAACOGuXd2']
except KeyError:
    print("환경 변수 'AZURE_OPENAI_API_KEY'가 설정되지 않았습니다.")
    subscription_key = input("Azure OpenAI API 키를 입력하세요: ")

api_version = "2024-02-15-preview" # 현재 사용 가능한 최신 API 버전을 확인하여 설정합니다.
                                   # "2024-12-01-preview"는 아직 출시되지 않은 버전일 수 있습니다.
                                   # 일반적으로 "2024-02-15-preview" 또는 "2023-05-15"를 사용합니다.

# Azure OpenAI 클라이언트 초기화
client = AzureOpenAI(
    api_version=api_version,
    azure_endpoint=endpoint,
    api_key=subscription_key,
)

# --- 대화 이력 저장을 위한 리스트 초기화 ---
# AI의 역할을 정의하는 'system' 메시지로 시작합니다.
messages = [
    {
        "role": "system",
        "content": "당신은 친절하고 도움이 되는 AI 어시스턴트입니다. 사용자 질문에 명확하고 간결하게 답변해주세요.",
    }
]

# --- 대화 루프 시작 ---
print("AI 어시스턴트와 대화를 시작합니다. '종료' 또는 'exit'를 입력하면 대화가 종료됩니다.")
print("-" * 50)

while True:
    user_input = input("사용자: ")

    # 프로그램 종료 조건
    if user_input.lower() in ["종료", "exit"]:
        print("대화를 종료합니다. 안녕!")
        break

    # 사용자 입력을 대화 이력에 추가
    messages.append({"role": "user", "content": user_input})

    try:
        # --- Azure OpenAI API 호출 ---
        # chat.completions.create 메서드를 사용하여 대화 이력을 전달하고 응답을 받습니다.
        response = client.chat.completions.create(
            messages=messages,
            max_tokens=1000,  # AI 응답의 최대 길이. 필요에 따라 조절.
            temperature=0.7,  # 창의성 조절 (0.0은 보수적, 1.0은 창의적)
            top_p=1.0,        # 샘플링 방식 조절
            model=deployment  # Azure에서 배포한 모델의 배포 이름을 사용합니다.
        )

        # AI 응답 추출
        ai_response = response.choices[0].message.content
        print(f"AI: {ai_response}")

        # AI 응답을 대화 이력에 추가
        messages.append({"role": "assistant", "content": ai_response})

    except openai.APIStatusError as e:
        print(f"OpenAI API 오류 발생 (상태 코드: {e.status_code}): {e.response}")
        print("API 호출 중 문제가 발생했습니다. 설정 확인 및 할당량을 확인해주세요. 대화를 계속하려면 다시 시도하거나, '종료'를 입력하세요.")
    except Exception as e:
        print(f"예상치 못한 오류 발생: {e}")
        print("대화를 계속하려면 다시 시도하거나, '종료'를 입력하세요.")

    print("-" * 50)