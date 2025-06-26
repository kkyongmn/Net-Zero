import requests

# Flask 서버의 엔드포인트 URL
API_URL = "http://127.0.0.1:5000/analyze"

def send_image(image_path):
    try:
        with open(image_path, "rb") as img:
            files = {"image": img}
            print(f"📤 '{image_path}' 파일 업로드 중...")
            response = requests.post(API_URL, files=files)

        # 응답 확인
        if response.status_code == 200:
            print("✅ 서버 응답 성공!")
            print("📦 응답 결과:")
            print(response.json())
        else:
            print(f"❌ 서버 응답 실패: {response.status_code}")
            print(response.text)

    except FileNotFoundError:
        print(f"❌ 파일을 찾을 수 없습니다: {image_path}")
    except Exception as e:
        print(f"❌ 예외 발생: {e}")

if __name__ == "__main__":
    image_path = input("📁 업로드할 이미지 파일 경로 입력: ")
    send_image(image_path)
