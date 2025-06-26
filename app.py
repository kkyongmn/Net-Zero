from flask import Flask, request, jsonify
from common.config import AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT
from common.utils import encode_image_to_base64
from services.vision_service import get_product_info_from_image, call_openai_vision_api
from services.carbon_estimator import get_carbon_footprint
from PIL import Image
from run_carbon_footprint_service import run_carbon_footprint_service
import os
# app.py
from function_app import AnalyzePoopBag
from azure.functions import HttpRequest
from run_carbon_footprint_service import run_carbon_footprint_service
import json

app = Flask(__name__)

@app.route("/analyze", methods=["POST"])
def analyze():
    mode = request.form.get("mode")
    if mode not in ("배변", "음식"):
        return jsonify({"error": 'mode는 "배변" 또는 "음식"이어야 합니다.'}), 400

    if "image" not in request.files:
        return jsonify({"error": "image 파일이 필요합니다."}), 400

    img = request.files["image"]
    os.makedirs("temp", exist_ok=True)
    path = os.path.join("temp", img.filename)
    img.save(path)

    try:
        if mode == "배변":
            with open(path, "rb") as f:
                body = f.read()
            # HttpRequest 객체 생성
            req = HttpRequest(
                method="POST",
                url="/api/PETZERO_MODEL",
                headers={},
                params={},
                route_params={},
                body=body
            )
            # Azure Function 호출
            func_resp = AnalyzePoopBag(req)
            result = json.loads(func_resp.get_body().decode())
            return jsonify({"mode": "배변", "result": result})

        else:  # mode == "음식"
            result = run_carbon_footprint_service(path)
            return jsonify({"mode": "음식", "result": result})

    finally:
        os.remove(path)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

