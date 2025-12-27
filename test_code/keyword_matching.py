"""
키워드 필터링 기능
PaddleOCR 결과에서 지정된 키워드만 필터링하여 반환하는 유틸리티 함수들

사용법:
1. KEYWORDS 리스트에 찾고자 하는 단어들을 추가
2. 우선순위 설정 (PRIORITY_KEYWORDS)
3. filter_ocr_results() 함수로 OCR 결과 필터링
"""

# --------------------------
# 설정: 찾고자 하는 키워드들
# --------------------------

# 앱별 키워드 설정
BAEMIN_KEYWORDS = [
    # 배민 키워드
    "-", "+", "거부", "접수"
]

COUPANG_KEYWORDS = [
    # 쿠팡 키워드
    "-5", "+5", "거절", "수락"
]

# 앱 감지용 키워드 (어떤 앱인지 판단)
APP_DETECTION_KEYWORDS = {
    "배민": ["거부", "접수"],
    "쿠팡": ["거절", "수락"]
}

# 제외할 키워드 (노이즈 텍스트)
# 주의: 영어+숫자 조합, 특수문자는 matches_exclude_pattern()에서 자동 제외됨
EXCLUDE_KEYWORDS = [
    "울", "지",          # 잘못 인식된 한글 단일 문자
    "LTOHA",             # 배민1을 잘못 인식한 텍스트
    "24,800원",          # 쿠팡 가격 정보 (불필요)
    "권장시간",          # 쿠팡 권장시간 텍스트 (불필요)
    "권장 시간"          # 쿠팡 권장시간 텍스트 (불필요)
]

# --------------------------
# 키워드 필터링 함수들
# --------------------------

def contains_keyword(text, keywords):
    """
    텍스트가 키워드 목록에 포함되는지 확인 (정확한 단어 매칭)
    
    Args:
        text (str): 검사할 텍스트
        keywords (list): 키워드 목록
    
    Returns:
        bool: 키워드 포함 여부
    """
    import re
    
    for keyword in keywords:
        # 특수문자 키워드 ("+", "-", "-5", "+5")는 정확히 매칭
        if keyword in ["+", "-", "-5", "+5"]:
            if keyword == text:
                return True
        # 일반 키워드는 단어 경계로 매칭
        else:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text, re.IGNORECASE):
                return True
    
    return False

def matches_variation_pattern(text):
    """
    바리에이션 텍스트 패턴 매칭 (포함할 패턴)
    
    Args:
        text (str): 검사할 텍스트
    
    Returns:
        bool: 바리에이션 패턴 매칭 여부
    """
    import re
    
    # 앱별 바리에이션 패턴
    baemin_patterns = [
        r"[A-Z0-9]{4}",             # 배민 주문번호: 4자리 포함 (예: BLQH, A5CB, C799)
        r"\d{1,2}~\d{2}분",         # 배민 시간 패턴: 시간~시간분 포함 (예: 20~25분, 5~10분)
        r"배달\s*[A-Z0-9]{4}",       # 배민 배달 주문번호: "배달 BLQH" 형태
    ]
    
    coupang_patterns = [
        r"[A-Z0-9]{6}",             # 쿠팡 주문번호: 6자리 포함 (예: 1B7S9E, 15YZRM)
        r"^\d{1,2}분$",             # 쿠팡 시간 패턴: 정확히 숫자분 (예: 10분, 5분)
    ]
    
    # 모든 패턴을 하나로 합침
    all_patterns = baemin_patterns + coupang_patterns
    
    for pattern in all_patterns:
        if re.search(pattern, text):
            return True
        
    
    return False

def matches_exclude_pattern(text):
    """
    제외할 바리에이션 텍스트 패턴 매칭
    
    Args:
        text (str): 검사할 텍스트
    
    Returns:
        bool: 제외 패턴 매칭 여부
    """
    import re
    
    # 제외할 패턴들
    exclude_patterns = [
        r"^[\.…]{2,}$",             # "……", "..." 등
        r"^[^\w가-힣\s\+\-]+$",     # 한글, 영어, 숫자, 공백, +, - 제외한 모든 문자
        r"^\d+,\d+원$",             # 순수 가격 정보만 (예: 24,800원, 28,300원)
        r"권장\s*시간",              # 권장시간 관련 텍스트
        r"LTOHA",                    # 배민1 오인식 텍스트
    ]
    
    for pattern in exclude_patterns:
        if re.search(pattern, text):
            return True
    
    return False

def get_keyword_priority(text, priority_keywords):
    """
    텍스트의 키워드 우선순위 계산
    
    Args:
        text (str): 검사할 텍스트
        priority_keywords (list): 우선순위 키워드 목록
    
    Returns:
        int: 우선순위 점수 (높을수록 우선순위 높음)
    """
    priority = 0
    text_lower = text.lower()
    
    for i, keyword in enumerate(priority_keywords):
        if keyword.lower() in text_lower:
            # 앞에 있을수록 높은 우선순위
            priority += len(priority_keywords) - i
    
    return priority

def detect_app(ocr_results):
    """
    OCR 결과에서 앱 종류를 감지
    
    Args:
        ocr_results (list): OCR 결과 리스트
    
    Returns:
        str: "배민" 또는 "쿠팡" 또는 None
    """
    for bbox, text, confidence in ocr_results:
        # 배민 감지
        for keyword in APP_DETECTION_KEYWORDS["배민"]:
            if keyword in text:
                return "배민"
        
        # 쿠팡 감지
        for keyword in APP_DETECTION_KEYWORDS["쿠팡"]:
            if keyword in text:
                return "쿠팡"
    
    return None

def filter_ocr_results_by_app(ocr_results, app_type):
    """
    앱별로 OCR 결과를 필터링
    
    Args:
        ocr_results (list): OCR 결과 리스트
        app_type (str): "배민" 또는 "쿠팡"
    
    Returns:
        list: 앱별 필터링된 OCR 결과
    """
    if app_type == "배민":
        target_keywords = BAEMIN_KEYWORDS
    elif app_type == "쿠팡":
        target_keywords = COUPANG_KEYWORDS
    else:
        return []
    
    print(f"[keyword_matching.py] {app_type} 앱 필터링 시작 - 전체 OCR 결과: {len(ocr_results)}개")
    
    filtered_results = []
    
    for bbox, text, confidence in ocr_results:
        print(f"[keyword_matching.py] 검사 중: '{text}' (신뢰도: {confidence:.2f})")
        
        # 제외 키워드 확인
        if contains_keyword(text, EXCLUDE_KEYWORDS):
            print(f"[keyword_matching.py] 제외 키워드로 필터링: '{text}'")
            continue
        
        # 제외 패턴 확인
        if matches_exclude_pattern(text):
            print(f"[keyword_matching.py] 제외 패턴으로 필터링: '{text}'")
            continue
        
        # 앱별 키워드 포함 확인
        keyword_match = contains_keyword(text, target_keywords)
        if keyword_match:
            print(f"[keyword_matching.py] 키워드 매칭: '{text}'")
            filtered_results.append((bbox, text, confidence))
            continue
        
        # 바리에이션 패턴 매칭
        pattern_match = matches_variation_pattern(text)
        if pattern_match:
            print(f"[keyword_matching.py] 패턴 매칭: '{text}'")
            filtered_results.append((bbox, text, confidence))
            continue
        
        print(f"[keyword_matching.py] 필터링됨: '{text}'")
    
    print(f"[keyword_matching.py] {app_type} 필터링 완료 - 결과: {len(filtered_results)}개")
    return filtered_results

# --------------------------
# 키워드 요약 함수
# --------------------------

def get_matched_keywords_summary(filtered_results, app_type):
    """
    앱별 필터링된 결과에서 매칭된 키워드와 바리에이션 패턴 요약을 반환
    
    Args:
        filtered_results (list): 필터링된 OCR 결과
        app_type (str): "배민" 또는 "쿠팡"
    
    Returns:
        tuple: (매칭된 키워드 목록, 바리에이션 패턴 목록)
    """
    if app_type == "배민":
        target_keywords = BAEMIN_KEYWORDS
    elif app_type == "쿠팡":
        target_keywords = COUPANG_KEYWORDS
    else:
        return [], []
    
    matched_keywords = set()
    matched_patterns = set()
    
    for _, text, _ in filtered_results:
        # 키워드 매칭 확인
        for keyword in target_keywords:
            if keyword.lower() in text.lower():
                matched_keywords.add(keyword)
        
        # 바리에이션 패턴 매칭 확인
        if matches_variation_pattern(text):
            import re
            
            # 배민 패턴 추출
            if app_type == "배민":
                time_match = re.search(r"\d{1,2}~\d{2}분", text)
                if time_match:
                    matched_patterns.add(f"배민 시간 패턴: {time_match.group()}")
                
                order_match = re.search(r"[A-Z0-9]{4}", text)
                if order_match:
                    matched_patterns.add(f"배민 주문번호: {order_match.group()}")
            
            # 쿠팡 패턴 추출
            elif app_type == "쿠팡":
                time_match = re.search(r"\d{1,2}분", text)
                if time_match:
                    matched_patterns.add(f"쿠팡 시간 패턴: {time_match.group()}")
                
                order_match = re.search(r"[A-Z0-9]{6}", text)
                if order_match:
                    matched_patterns.add(f"쿠팡 주문번호: {order_match.group()}")
    
    return sorted(matched_keywords), sorted(matched_patterns)

def get_app_summary_with_coordinates(filtered_results, app_type):
    """
    앱별 필터링된 결과에서 주문번호, 시간, 버튼 위치 정보를 요약하여 반환
    
    Args:
        filtered_results (list): 필터링된 OCR 결과
        app_type (str): "배민" 또는 "쿠팡"
    
    Returns:
        dict: 앱별 요약 정보 (주문번호, 시간, 버튼 위치)
    """
    import re
    
    print(f"[keyword_matching.py] {app_type} 앱 정보 추출 중...")
    
    summary = {
        "order_number": None,
        "time": None,
        "buttons": {}
    }
    
    for bbox, text, confidence in filtered_results:
        # 주문번호 추출 (더 유연한 패턴 매칭)
        if app_type == "배민":
            # 배민 주문번호: 4자리 포함 또는 "배달 BLQH" 형태
            order_match = re.search(r"(?:배달\s*)?([A-Z0-9]{4})", text)
            if order_match and not summary["order_number"]:
                summary["order_number"] = order_match.group(1)
                print(f"[keyword_matching.py] 배민 주문번호 감지: {order_match.group(1)}")
            
            # 시간 추출 (유연한 패턴)
            time_match = re.search(r"(\d{1,2}~\d{2}분)", text)
            if time_match and not summary["time"]:
                summary["time"] = time_match.group(1)
                print(f"[keyword_matching.py] 배민 시간 감지: {time_match.group(1)}")
        
        elif app_type == "쿠팡":
            # 쿠팡 주문번호: 6자리 포함 (주문번호+가격 조합에서도 추출)
            order_match = re.search(r"([A-Z0-9]{6})", text)
            if order_match and not summary["order_number"]:
                summary["order_number"] = order_match.group(1)
                print(f"[keyword_matching.py] 쿠팡 주문번호 감지: {order_match.group(1)}")
            
            # 시간 추출 (정확한 패턴, 권장시간 제외)
            time_match = re.search(r"(\d{1,2}분)", text)
            if time_match and not summary["time"] and "권장" not in text:
                summary["time"] = time_match.group(1)
                print(f"[keyword_matching.py] 쿠팡 시간 감지: {time_match.group(1)}")
        
        # 버튼 위치 추출 (전체화면 기준 좌표)
        if app_type == "배민":
            if text in ["-", "+", "거부", "접수"]:
                # bbox의 중심점 계산 (전체화면 기준, 더 정확한 방법)
                left_x = min(point[0] for point in bbox)
                right_x = max(point[0] for point in bbox)
                top_y = min(point[1] for point in bbox)
                bottom_y = max(point[1] for point in bbox)
                center_x = (left_x + right_x) // 2
                center_y = (top_y + bottom_y) // 2
                summary["buttons"][text] = (center_x, center_y)
                print(f"[keyword_matching.py] 배민 '{text}' 버튼 위치 (전체화면 기준): ({center_x}, {center_y})")
            
            # 배민 시간 패턴에서 -, + 버튼 추출 (예: -15~20분+)
            elif re.search(r"-\d+~\d+분\+", text):
                # bbox의 중심점 계산 (더 정확한 방법)
                left_x = min(point[0] for point in bbox)
                right_x = max(point[0] for point in bbox)
                top_y = min(point[1] for point in bbox)
                bottom_y = max(point[1] for point in bbox)
                center_x = (left_x + right_x) // 2
                center_y = (top_y + bottom_y) // 2
                
                # 시간 패턴의 왼쪽과 오른쪽에 -, + 버튼 위치 추정
                bbox_width = max(point[0] for point in bbox) - min(point[0] for point in bbox)
                left_x = center_x - bbox_width // 3
                right_x = center_x + bbox_width // 3
                
                summary["buttons"]["-"] = (left_x, center_y)
                summary["buttons"]["+"] = (right_x, center_y)
                print(f"[keyword_matching.py] 배민 시간 패턴에서 '-' 버튼 위치 (전체화면 기준): ({left_x}, {center_y})")
                print(f"[keyword_matching.py] 배민 시간 패턴에서 '+' 버튼 위치 (전체화면 기준): ({right_x}, {center_y})")
        
        elif app_type == "쿠팡":
            if text in ["-5", "+5", "거절", "수락"]:
                # bbox의 중심점 계산 (전체화면 기준, 더 정확한 방법)
                left_x = min(point[0] for point in bbox)
                right_x = max(point[0] for point in bbox)
                top_y = min(point[1] for point in bbox)
                bottom_y = max(point[1] for point in bbox)
                center_x = (left_x + right_x) // 2
                center_y = (top_y + bottom_y) // 2
                summary["buttons"][text] = (center_x, center_y)
                print(f"[keyword_matching.py] 쿠팡 '{text}' 버튼 위치 (전체화면 기준): ({center_x}, {center_y})")
    
    return summary