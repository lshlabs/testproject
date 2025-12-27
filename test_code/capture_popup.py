import win32gui
import win32ui
import win32con
from PIL import Image
import os
import time

def capture_popup_window(window_title="Popup Simulator", timeout=60, check_interval=0.5):
    """
    팝업 창을 캡처하여 PNG 파일로 저장하는 함수
    팝업이 등장할 때까지 대기 후 캡처
    
    Args:
        window_title (str): 캡처할 창의 제목
        timeout (int): 최대 대기 시간 (초), 기본값 60초
        check_interval (float): 팝업 확인 간격 (초), 기본값 0.5초
    
    Returns:
        str: 저장된 PNG 파일 경로, 실패시 None
    """
    
    # -------------------------------------------------
    # 1. 팝업 창이 등장할 때까지 대기
    # -------------------------------------------------
    print(f"[capture_popup.py] '{window_title}' 팝업 창을 기다리는 중...")
    start_time = time.time()
    hwnd = None
    
    while time.time() - start_time < timeout:
        hwnd = win32gui.FindWindow(None, window_title)
        
        if hwnd:
            print(f"[capture_popup.py] 팝업 창 발견! (대기 시간: {time.time() - start_time:.1f}초)")
            break
        
        time.sleep(check_interval)
    
    if not hwnd:
        print(f"[capture_popup.py] '{window_title}' 창을 찾을 수 없습니다. (타임아웃: {timeout}초)")
        return None
    
    # -------------------------------------------------
    # 2. 창 크기 정보 가져오기
    # -------------------------------------------------
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    width = right - left
    height = bottom - top
    
    print(f"[capture_popup.py] 창 위치 및 크기: ({left}, {top}), {width}x{height}")
    
    # -------------------------------------------------
    # 3. 화면 캡처
    # -------------------------------------------------
    hwndDC = win32gui.GetWindowDC(hwnd)  # 창 DC 가져오기
    mfcDC = win32ui.CreateDCFromHandle(hwndDC)
    saveDC = mfcDC.CreateCompatibleDC()
    
    saveBitMap = win32ui.CreateBitmap()
    saveBitMap.CreateCompatibleBitmap(mfcDC, width, height)
    saveDC.SelectObject(saveBitMap)
    
    # 화면 복사
    saveDC.BitBlt((0, 0), (width, height), mfcDC, (0, 0), win32con.SRCCOPY)
    
    # -------------------------------------------------
    # 4. 파일 저장 (BMP로 임시 저장 후 PNG로 변환)
    # -------------------------------------------------
    # results 폴더 생성
    results_dir = r"C:\Users\Administrator\Desktop\testproject\results"
    os.makedirs(results_dir, exist_ok=True)
    
    # 임시 BMP 파일로 저장
    temp_bmp_file = "temp_popup_capture.bmp"
    saveBitMap.SaveBitmapFile(saveDC, temp_bmp_file)
    
    # BMP를 PIL Image로 열어서 PNG로 변환
    img = Image.open(temp_bmp_file)
    png_file = os.path.join(results_dir, "popup_capture.png")
    img.save(png_file, "PNG")
    
    # 임시 BMP 파일 삭제
    os.remove(temp_bmp_file)
    
    print(f"[capture_popup.py] 창 캡처 저장 완료: {png_file}")
    
    # -------------------------------------------------
    # 5. 메모리 정리
    # -------------------------------------------------
    win32gui.DeleteObject(saveBitMap.GetHandle())
    saveDC.DeleteDC()
    mfcDC.DeleteDC()
    win32gui.ReleaseDC(hwnd, hwndDC)
    
    return png_file

# 테스트용 실행 코드
if __name__ == "__main__":
    capture_popup_window()
