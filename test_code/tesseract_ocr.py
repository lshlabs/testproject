"""
Tesseract OCR
"""

import pytesseract
from PIL import Image
from capture_popup import capture_popup_window
from ocr_utils import load_image_as_bgr, draw_ocr_results, save_ocr_result, print_ocr_results

# Tesseract 경로 설정 (Windows)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# --------------------------
# 1. 팝업 창 캡처
# --------------------------
print("[tesseract_ocr.py] 팝업 창 캡처 대기 중...")
captured_image_path = capture_popup_window("Popup Simulator")

if not captured_image_path:
    print("[tesseract_ocr.py] 팝업 창을 찾을 수 없습니다. 프로그램을 종료합니다.")
    exit()

print(f"[tesseract_ocr.py] 캡처 완료: {captured_image_path}")

# --------------------------
# 2. 이미지 로드
# --------------------------
image = Image.open(captured_image_path)

# --------------------------
# 3. Tesseract OCR로 텍스트 분석
# --------------------------
print("[tesseract_ocr.py] Tesseract OCR 텍스트 분석 중...")
# 한국어 + 영어 인식
custom_config = r'--oem 3 --psm 6'
data = pytesseract.image_to_data(image, lang='kor+eng', config=custom_config, output_type=pytesseract.Output.DICT)
print(f"[tesseract_ocr.py] 분석 완료!")

# --------------------------
# 4. 결과를 EasyOCR 형식으로 변환
# --------------------------
result = []
n_boxes = len(data['text'])
for i in range(n_boxes):
    if int(data['conf'][i]) > 0:  # 신뢰도가 0보다 큰 것만
        (x, y, w, h) = (data['left'][i], data['top'][i], data['width'][i], data['height'][i])
        bbox = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
        text = data['text'][i]
        conf = float(data['conf'][i]) / 100.0  # 0~100을 0~1로 변환
        result.append((bbox, text, conf))

# 결과 출력
print_ocr_results(result, engine_name="Tesseract OCR")

# 결과 이미지 생성 및 저장
screenshot_bgr = load_image_as_bgr(captured_image_path)
result_image = draw_ocr_results(screenshot_bgr, result)
save_ocr_result(result_image, filename="tesseract_result.png", show=True)

