"""
EasyOCR
"""

import easyocr
from capture_popup import capture_popup_window
from ocr_utils import load_image_as_bgr, draw_ocr_results, save_ocr_result, print_ocr_results

# --------------------------
# 1. 팝업 창 캡처
# --------------------------
print("[easy_ocr.py] 팝업 창 캡처 대기 중...")
captured_image_path = capture_popup_window("Popup Simulator")

if not captured_image_path:
    print("[easy_ocr.py] 팝업 창을 찾을 수 없습니다. 프로그램을 종료합니다.")
    exit()

print(f"[easy_ocr.py] 캡처 완료: {captured_image_path}")

# --------------------------
# 2. 이미지 로드
# --------------------------
screenshot_bgr = load_image_as_bgr(captured_image_path)

# --------------------------
# 3. EasyOCR로 텍스트 분석
# --------------------------
print("[easy_ocr.py] EasyOCR 텍스트 분석 중...")
reader = easyocr.Reader(['ko', 'en'], gpu=False)
result = reader.readtext(screenshot_bgr)
print(f"[easy_ocr.py] 분석 완료!")

# --------------------------
# 4. 결과 처리
# --------------------------
# 결과 출력
print_ocr_results(result, engine_name="EasyOCR")

# 결과 이미지 생성 및 저장
result_image = draw_ocr_results(screenshot_bgr, result)
save_ocr_result(result_image, filename="easyocr_result.png", show=True)
