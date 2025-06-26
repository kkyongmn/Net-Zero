from flask import Flask, request, jsonify
from common.config import AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT
from common.utils import encode_image_to_base64
from services.vision_service import get_product_info_from_image, call_openai_vision_api
from services.carbon_estimator import get_carbon_footprint
from PIL import Image
from run_carbon_footprint_service import run_carbon_footprint_service
import os

# Flask 서버 초기화
app = Flask(__name__)

# 환경 변수 확인 (Azure에 등록한 값 사용)
if not AZURE_OPENAI_API_KEY or not AZURE_OPENAI_ENDPOINT:
   print("❌ 환경 변수 누락: AZURE_OPENAI_API_KEY 또는 AZURE_OPENAI_ENDPOINT 없음")

# 분석 API
@app.route("/analyze", methods=["POST"])
def analyze():
    if "image" not in request.files:
        return jsonify({"error": "이미지 파일(image)이 포함되어야 합니다."}), 400

    image_file = request.files["image"]

    # 임시 저장
    os.makedirs("temp", exist_ok=True)
    temp_path = os.path.join("temp", image_file.filename)
    image_file.save(temp_path)

    try:
        result = run_carbon_footprint_service(temp_path)
        return jsonify({"result": result}) #json 형태로 결과값 반환
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

