import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cv2

def draw_ocr_results(image_array, ocr_results, font_size=20, app_type=None):
    """
    OCR 결과를 이미지에 그리는 함수 (좌표값을 점으로 표시)
    
    Args:
        image_array: numpy 배열 형태의 이미지 (BGR)
        ocr_results: OCR 결과 리스트 [(bbox, text, prob), ...]
        font_size: 텍스트 폰트 크기
        app_type: 앱 타입 ("배민" 또는 "쿠팡")
    
    Returns:
        PIL.Image: 결과가 그려진 이미지
    """
    print(f"[ocr_utils.py] OCR 결과 이미지 그리기 시작 (앱 타입: {app_type})")
    
    image = Image.fromarray(image_array)
    draw = ImageDraw.Draw(image)
    
    # 한글 지원 폰트 로드 (Windows 기본 폰트 사용)
    try:
        font_path = r"C:\Windows\Fonts\malgun.ttf"  # 맑은 고딕
        font = ImageFont.truetype(font_path, size=font_size)
        small_font = ImageFont.truetype(font_path, size=font_size-5)
    except Exception as e:
        print(f"[ocr_utils.py] 폰트 로드 실패: {e}")
        print("[ocr_utils.py] 기본 폰트를 사용합니다. (한글이 깨질 수 있습니다)")
        font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # 앱별 색상 설정
    if app_type == "배민":
        point_color = "red"
        text_color = "red"
        print("[ocr_utils.py] 배민 앱 색상 (빨간색) 적용")
    elif app_type == "쿠팡":
        point_color = "blue"
        text_color = "blue"
        print("[ocr_utils.py] 쿠팡 앱 색상 (파란색) 적용")
    else:
        point_color = "green"
        text_color = "green"
        print("[ocr_utils.py] 기본 색상 (초록색) 적용")
    
    import re
    
    for i, (bbox, text, prob) in enumerate(ocr_results):
        # bbox의 중심점 계산 (더 정확한 방법: min/max 사용)
        left_x = min(point[0] for point in bbox)
        right_x = max(point[0] for point in bbox)
        top_y = min(point[1] for point in bbox)
        bottom_y = max(point[1] for point in bbox)
        center_x = (left_x + right_x) // 2
        center_y = (top_y + bottom_y) // 2
        
        # 주문번호 패턴이 포함된 경우 주문번호만 추출하고 좌표 재계산
        display_text = text
        order_coord_adjusted = False
        adjusted_bbox = None  # 주문번호 부분의 bbox (재계산된 경우)
        
        if app_type == "배민":
            # 배민 주문번호: 4자리 (예: 0A4T, 0TRU)
            order_match = re.search(r"([A-Z0-9]{4})", text)
            if order_match and ("원" in text or "·" in text):
                # 가격이나 구분자가 포함된 경우 주문번호만 추출
                display_text = order_match.group(1)
                # 주문번호는 왼쪽에 위치하므로 bbox의 왼쪽 부분 좌표 사용
                # 전체 텍스트 길이 대비 주문번호 길이 비율로 좌표 조정
                order_start_pos = order_match.start()
                order_end_pos = order_match.end()
                total_length = len(text)
                
                # bbox의 왼쪽과 오른쪽 경계 찾기
                left_x = min(point[0] for point in bbox)
                right_x = max(point[0] for point in bbox)
                top_y = min(point[1] for point in bbox)
                bottom_y = max(point[1] for point in bbox)
                
                # 주문번호 부분의 x 좌표 계산 (텍스트 비율 기반)
                # 주문번호가 시작하는 위치까지의 비율
                ratio_start = order_start_pos / total_length if total_length > 0 else 0
                ratio_end = order_end_pos / total_length if total_length > 0 else 1
                
                # 주문번호 부분의 x 좌표 범위
                order_left_x = left_x + int((right_x - left_x) * ratio_start)
                order_right_x = left_x + int((right_x - left_x) * ratio_end)
                
                # 주문번호 부분의 중심점
                center_x = (order_left_x + order_right_x) // 2
                center_y = (top_y + bottom_y) // 2
                
                # 주문번호 부분의 bbox 재계산 (사각형)
                adjusted_bbox = [
                    (order_left_x, top_y),
                    (order_right_x, top_y),
                    (order_right_x, bottom_y),
                    (order_left_x, bottom_y)
                ]
                order_coord_adjusted = True
        elif app_type == "쿠팡":
            # 쿠팡 주문번호: 6자리 (예: 06DKSN, 0EYX7D)
            order_match = re.search(r"([A-Z0-9]{6})", text)
            if order_match and ("원" in text or "·" in text):
                # 가격이나 구분자가 포함된 경우 주문번호만 추출
                display_text = order_match.group(1)
                # 주문번호는 왼쪽에 위치하므로 bbox의 왼쪽 부분 좌표 사용
                # 전체 텍스트 길이 대비 주문번호 길이 비율로 좌표 조정
                order_start_pos = order_match.start()
                order_end_pos = order_match.end()
                total_length = len(text)
                
                # bbox의 왼쪽과 오른쪽 경계 찾기
                left_x = min(point[0] for point in bbox)
                right_x = max(point[0] for point in bbox)
                top_y = min(point[1] for point in bbox)
                bottom_y = max(point[1] for point in bbox)
                
                # 주문번호 부분의 x 좌표 계산 (텍스트 비율 기반)
                # 주문번호가 시작하는 위치까지의 비율
                ratio_start = order_start_pos / total_length if total_length > 0 else 0
                ratio_end = order_end_pos / total_length if total_length > 0 else 1
                
                # 주문번호 부분의 x 좌표 범위
                order_left_x = left_x + int((right_x - left_x) * ratio_start)
                order_right_x = left_x + int((right_x - left_x) * ratio_end)
                
                # 주문번호 부분의 중심점
                center_x = (order_left_x + order_right_x) // 2
                center_y = (top_y + bottom_y) // 2
                
                # 주문번호 부분의 bbox 재계산 (사각형)
                adjusted_bbox = [
                    (order_left_x, top_y),
                    (order_right_x, top_y),
                    (order_right_x, bottom_y),
                    (order_left_x, bottom_y)
                ]
                order_coord_adjusted = True
        
        # bbox를 사각형으로 그리기 (OCR 인식 영역 시각화)
        # 주문번호가 재계산된 경우 조정된 bbox 사용, 아니면 원본 bbox 사용
        if adjusted_bbox:
            bbox_points = adjusted_bbox
        else:
            bbox_points = [tuple(point) for point in bbox]
        
        # bbox 다각형 그리기 (bbox가 기울어져 있을 수 있음)
        # 점들을 연결하여 닫힌 다각형으로 그리기
        if len(bbox_points) >= 3:
            # 다각형 그리기 (자동으로 닫힘)
            draw.polygon(bbox_points, outline=point_color, width=2)
            
            # 각 점에도 작은 원 표시 (디버깅용)
            for point in bbox_points:
                draw.ellipse([point[0] - 3, point[1] - 3, 
                             point[0] + 3, point[1] + 3], 
                             fill="yellow", outline="black", width=1)
        
        # 중심점에 점 그리기 (원형)
        point_radius = 8
        draw.ellipse([center_x - point_radius, center_y - point_radius, 
                     center_x + point_radius, center_y + point_radius], 
                     fill=point_color, outline="white", width=2)
        
        # 텍스트와 좌표 정보 표시
        text_bbox = draw.textbbox((center_x + 15, center_y - 15), display_text, font=font)
        draw.rectangle(text_bbox, fill="white", outline=point_color, width=2)
        draw.text((center_x + 15, center_y - 15), display_text, fill=text_color, font=font)
        
        # 좌표 정보 표시
        coord_text = f"({center_x}, {center_y})"
        coord_bbox = draw.textbbox((center_x + 15, center_y + 5), coord_text, font=small_font)
        draw.rectangle(coord_bbox, fill="black")
        draw.text((center_x + 15, center_y + 5), coord_text, fill="yellow", font=small_font)
        
        if order_coord_adjusted:
            print(f"[ocr_utils.py] {i+1}. '{display_text}' 좌표: ({center_x}, {center_y}) [주문번호 좌표 조정됨]")
        else:
            # bbox 정보 상세 출력 (디버깅용)
            bbox_info = f"bbox: {bbox_points}, 범위: x[{left_x}-{right_x}], y[{top_y}-{bottom_y}]"
            print(f"[ocr_utils.py] {i+1}. '{display_text}' 좌표: ({center_x}, {center_y}) | {bbox_info}")
    
    print(f"[ocr_utils.py] 총 {len(ocr_results)}개의 요소가 점으로 표시되었습니다.")
    return image

def save_ocr_result(image, filename="ocr_result.png", show=True):
    """
    OCR 결과 이미지를 저장하는 함수
    
    Args:
        image: PIL.Image 객체
        filename: 저장할 파일명
        show: 이미지를 화면에 표시할지 여부
    
    Returns:
        str: 저장된 파일 경로
    """
    save_dir = r"C:\Users\Administrator\Desktop\testproject\results"
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, filename)
    
    image.save(save_path)
    print(f"[ocr_utils.py] 결과 이미지 저장: {save_path}")
    
    if show:
        image.show()
    
    return save_path

def print_ocr_results(ocr_results, engine_name="OCR"):
    """
    OCR 결과를 콘솔에 출력하는 함수
    
    Args:
        ocr_results: OCR 결과 리스트 [(bbox, text, prob), ...]
        engine_name: OCR 엔진 이름
    """
    print(f"\n=== {engine_name} 인식 결과 ===")
    for i, (bbox, text, prob) in enumerate(ocr_results, 1):
        print(f"{i}. 텍스트: '{text}' (신뢰도: {prob:.2f})")
    
    print(f"[ocr_utils.py] 총 {len(ocr_results)}개의 텍스트가 인식되었습니다.")

def load_image_as_bgr(image_path):
    """
    이미지를 BGR 형태의 numpy 배열로 로드하는 함수
    
    Args:
        image_path: 이미지 파일 경로
    
    Returns:
        numpy.ndarray: BGR 형태의 이미지 배열
    """
    screenshot = Image.open(image_path)
    screenshot_np = np.array(screenshot)
    screenshot_bgr = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)
    return screenshot_bgr

