import requests
#ㅎ
# 로컬에서 실행 중인 Azure Function의 주소
FUNCTION_URL = "http://localhost:7071/api/PETZERO_MODEL"
# 보낼 이미지 파일 경로
# IMAGE_PATH = "answer.png"
IMAGE_PATH = "test1.jpeg"


# 요청 헤더 (이미지 파일을 보낼 것이므로 Content-Type은 필요 없음)
# 서버(Azure Function)가 'application/octet-stream'으로 처리
headers = {
    'Content-Type': 'application/octet-stream'
}

# 이미지 파일을 바이너리 모드로 열어서 요청 본문에 담아 POST 전송
with open(IMAGE_PATH, 'rb') as f:
    image_data = f.read()

try:
    print(f"'{IMAGE_PATH}' 파일을 '{FUNCTION_URL}'로 전송합니다...")
    
    response = requests.post(FUNCTION_URL, headers=headers, data=image_data)
    
    # 응답 상태 코드 확인
    response.raise_for_status() 
    
    # 성공 시, 응답 받은 JSON 데이터 출력
    result = response.json()
    print("\n--- 응답 결과 ---")
    print(f"메시지: {result['message']}")
    print(f"점수: {result['score']}")
    print(f"예측 태그: {result['tagName']}")
    print(f"확률: {result['probability']:.2%}")
    print("--------------------")

except requests.exceptions.RequestException as e:
    print(f"\n오류 발생: {e}")
    if e.response:
        print(f"상태 코드: {e.response.status_code}")
        print(f"응답 내용: {e.response.text}")
