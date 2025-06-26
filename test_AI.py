import requests

# ① Flask 서버 URL 설정 (로컬 또는 원격)
API_URL = "https://pet-zero-awgagdavgkhtehe0.koreacentral-01.azurewebsites.net/analyze"  # 필요에 따라 수정하세요

def main():
    # 1. 이미지 경로 입력 받기
    image_path = input("업로드할 이미지 파일 경로를 입력하세요: ").strip()

    # 2. 모드 입력 받기
    mode = input("모드를 선택하세요 ('배변' 또는 '음식'): ").strip()
    if mode not in ("배변", "음식"):
        print("❌ 잘못된 모드입니다. '배변' 또는 '음식' 중 하나를 입력하세요.")
        return

    try:
        # 3. 파일 열어서 POST 요청 보내기
        with open(image_path, "rb") as f:
            files = {"image": f}
            data = {"mode": mode}
            print(f"📤 '{image_path}' 을(를) '{mode}' 모드로 업로드 중...")
            response = requests.post(API_URL, files=files, data=data)

        # 4. 응답 처리
        if response.status_code == 200:
            print("✅ 서버 응답 성공:")
            print(response.json())
        else:
            print(f"❌ 서버 응답 오류: {response.status_code}")
            print(response.text)

    except FileNotFoundError:
        print(f"❌ 파일을 찾을 수 없습니다: {image_path}")
    except Exception as e:
        print(f"❌ 예외 발생: {e}")

if __name__ == "__main__":
    main()
