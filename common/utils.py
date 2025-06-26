import base64

# --- 헬퍼 함수: 이미지 파일을 Base64로 인코딩 ---
def encode_image_to_base64(image_path):
    """
    주어진 이미지 파일 경로를 Base64 문자열로 인코딩합니다.
    """
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    except FileNotFoundError:
        print(f"오류: 파일을 찾을 수 없습니다 - {image_path}")
        return None
    except Exception as e:
        print(f"이미지 인코딩 중 오류 발생: {e}")
        return None