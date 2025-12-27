"""
PaddleOCR - 공식 GitHub 기준
https://github.com/PaddlePaddle/PaddleOCR

설치:
pip install paddleocr
"""

from paddleocr import PaddleOCR
from capture_popup import capture_popup_window
from ocr_utils import load_image_as_bgr, draw_ocr_results, save_ocr_result, print_ocr_results
from keyword_matching import detect_app, filter_ocr_results_by_app, get_matched_keywords_summary, get_app_summary_with_coordinates
from coordinate_adjuster import adjust_coordinates
import warnings
warnings.filterwarnings('ignore')

# --------------------------
# 1. 팝업 창 캡처
# --------------------------
print("[paddle_ocr.py] 팝업 창 캡처 대기 중...")
captured_image_path = capture_popup_window("Popup Simulator")

if not captured_image_path:
    print("[paddle_ocr.py] 팝업 창을 찾을 수 없습니다. 프로그램을 종료합니다.")
    exit()

print(f"[paddle_ocr.py] 캡처 완료: {captured_image_path}")

# 전체화면 해상도 정보 추가
import cv2
import numpy as np
captured_image = cv2.imread(captured_image_path)
if captured_image is not None:
    height, width = captured_image.shape[:2]
    print(f"[paddle_ocr.py] 감지된 전체화면 해상도: {width}x{height}")
else:
    print("[paddle_ocr.py] 캡처된 이미지를 읽을 수 없습니다.")

# --------------------------
# 2. PaddleOCR 초기화
# --------------------------
print("[paddle_ocr.py] PaddleOCR 초기화 중...")
# 공식 문서: https://github.com/PaddlePaddle/PaddleOCR
# 기본 설정: DBNet + CRNN 조합 (실무 기본형)
# - 탐지: DBNet (DB) - 텍스트 영역 탐지
# - 인식: CRNN - 텍스트 내용 인식
# - 장점: 경량, 빠르고 안정적, 설치 직후 바로 사용 가능
# - 단점: 손글씨/특수문자 정확도는 떨어짐
# 
# bbox 좌표 정확도 개선을 위한 파라미터 조정:
# - det_db_unclip_ratio: 기본 2.0 → 1.5 (박스를 더 타이트하게, 텍스트 경계에 근접)
# - det_db_box_thresh: 기본 0.5 → 0.6 (경계를 더 날카롭게, 오차 감소)
# - use_angle_cls: 각도 보정 활성화 (기울어진 텍스트 정확도 향상)
ocr = PaddleOCR(
    lang='korean',
    det_db_unclip_ratio=1.5,  # 박스를 더 타이트하게 (기본 2.0)
    det_db_box_thresh=0.6,    # 경계를 더 날카롭게 (기본 0.5)
    use_angle_cls=True        # 각도 보정 활성화
)
print("[paddle_ocr.py] 초기화 완료! (bbox 정확도 개선 파라미터 적용)")

# --------------------------
# 3. PaddleOCR로 텍스트 분석
# --------------------------
print("[paddle_ocr.py] PaddleOCR 텍스트 분석 중...")
paddle_result = ocr.ocr(captured_image_path)
print(f"[paddle_ocr.py] 분석 완료!")

# --------------------------
# 4. 결과를 공통 형식으로 변환
# --------------------------
result = []

# PaddleOCR 3.0+ 버전: OCRResult 객체
if paddle_result and len(paddle_result) > 0:
    ocr_result = paddle_result[0]
    
    # OCRResult에서 필요한 정보 추출
    rec_texts = ocr_result['rec_texts']
    rec_scores = ocr_result['rec_scores']
    rec_polys = ocr_result['rec_polys']
    
    
    # 각 텍스트를 순회하며 결과 생성
    for i in range(len(rec_texts)):
        text = rec_texts[i]
        conf = float(rec_scores[i])
        bbox_points = rec_polys[i]
        
        # bbox를 리스트 형식으로 변환
        bbox = [[int(x), int(y)] for x, y in bbox_points]
        result.append((bbox, text, conf))

# --------------------------
# 5. 앱 감지 및 키워드 필터링
# --------------------------
# 앱 감지
detected_app = detect_app(result)

if detected_app:
    if detected_app == "배민":
        print("[paddle_ocr.py] '배민' 팝업이 감지되었습니다.")
    elif detected_app == "쿠팡":
        print("[paddle_ocr.py] '쿠팡이츠' 팝업이 감지되었습니다.")
    
    # 앱별 키워드 필터링 적용
    filtered_results = filter_ocr_results_by_app(result, detected_app)
    
    # --------------------------
    # 6. 결과 처리
    # --------------------------
    if filtered_results:
        # 앱별 요약 정보 추출
        app_summary = get_app_summary_with_coordinates(filtered_results, detected_app)
        
        # 요약 정보 출력
        if detected_app == "배민":
            print(f"[paddle_ocr.py] 주문번호: {app_summary['order_number']}")
            print(f"[paddle_ocr.py] 현재 설정시간: {app_summary['time']}")
            
            # 버튼 위치 출력
            for button_text in ["-", "+", "거부", "접수"]:
                if button_text in app_summary['buttons']:
                    x, y = app_summary['buttons'][button_text]
                    print(f"[paddle_ocr.py] '{button_text}'버튼 위치: ({x}, {y})")
            
            # 좌표 미세 조정 GUI 실행
            print("\n[paddle_ocr.py] 좌표 미세 조정 GUI를 실행합니다...")
            adjusted_coords = adjust_coordinates(
                captured_image_path,
                app_summary['buttons'],
                detected_app
            )
            
            if adjusted_coords:
                # 조정된 좌표로 업데이트
                app_summary['buttons'] = adjusted_coords
                print("\n[paddle_ocr.py] 조정된 최종 좌표:")
                for button_text, (x, y) in adjusted_coords.items():
                    print(f"[paddle_ocr.py] '{button_text}' 버튼 위치: ({x}, {y})")
            else:
                print("\n[paddle_ocr.py] 좌표 조정이 취소되었습니다. 원본 좌표를 사용합니다.")
        
        elif detected_app == "쿠팡":
            print(f"[paddle_ocr.py] 주문번호: {app_summary['order_number']}")
            print(f"[paddle_ocr.py] 현재 설정시간: {app_summary['time']}")
            
            # 버튼 위치 출력
            for button_text in ["-5", "+5", "거절", "수락"]:
                if button_text in app_summary['buttons']:
                    x, y = app_summary['buttons'][button_text]
                    print(f"[paddle_ocr.py] '{button_text}'버튼 위치: ({x}, {y})")
        
        # 좌표 미세 조정 GUI 실행
        print("\n[paddle_ocr.py] 좌표 미세 조정 GUI를 실행합니다...")
        adjusted_coords = adjust_coordinates(
            captured_image_path,
            app_summary['buttons'],
            detected_app
        )
        
        if adjusted_coords:
            # 조정된 좌표로 업데이트
            app_summary['buttons'] = adjusted_coords
            print("\n[paddle_ocr.py] 조정된 최종 좌표:")
            for button_text, (x, y) in adjusted_coords.items():
                print(f"[paddle_ocr.py] '{button_text}' 버튼 위치: ({x}, {y})")
        else:
            print("\n[paddle_ocr.py] 좌표 조정이 취소되었습니다. 원본 좌표를 사용합니다.")
        
        # 앱별 키워드 필터링된 결과 이미지 생성 및 저장
        screenshot_bgr = load_image_as_bgr(captured_image_path)
        result_image = draw_ocr_results(screenshot_bgr, filtered_results, app_type=detected_app)
        save_ocr_result(result_image, filename=f"paddleocr_{detected_app.lower()}_result.png", show=True)
        
    else:
        print(f"[paddle_ocr.py] {detected_app} 매칭되는 키워드가 없습니다.")
        
        # 전체 결과 이미지 생성 및 저장
        screenshot_bgr = load_image_as_bgr(captured_image_path)
        result_image = draw_ocr_results(screenshot_bgr, result, app_type=detected_app)
        save_ocr_result(result_image, filename="paddleocr_result.png", show=True)
        
else:
    print("[paddle_ocr.py] 앱을 감지할 수 없습니다.")
    
    # 전체 결과 이미지 생성 및 저장
    screenshot_bgr = load_image_as_bgr(captured_image_path)
    result_image = draw_ocr_results(screenshot_bgr, result, app_type=None)
    save_ocr_result(result_image, filename="paddleocr_result.png", show=True)
