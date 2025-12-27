import tkinter as tk
from PIL import Image, ImageTk
import ctypes
import sys
import time

def show_popup(image_path, position="top-right", scale=1.0, duration=10000, popup_id=None):
    """
    image_path : 이미지 파일 경로
    position   : 'top-right', 'bottom-right', 'center'
    scale      : 원본 이미지 대비 크기 비율 (예: 0.8 -> 80%)
    duration   : 팝업 표시 시간 (밀리초)
    popup_id   : 팝업 식별자 ("first" 또는 "second")
    """

    # 화면 해상도 가져오기
    user32 = ctypes.windll.user32
    screen_w, screen_h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)

    # tkinter 윈도우 생성
    root = tk.Toplevel()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.title("Popup Simulator")

    # 이미지 불러오기
    img = Image.open(image_path)
    orig_w, orig_h = img.size

    # 원본 비율 유지하며 scale 적용
    new_w = int(orig_w * scale)
    new_h = int(orig_h * scale)
    img = img.resize((new_w, new_h), Image.LANCZOS)

    tk_img = ImageTk.PhotoImage(img)

    # 위치 계산
    if position == "top-right":
        x, y = screen_w - new_w, 0
    elif position == "bottom-right":
        x, y = screen_w - new_w, screen_h - new_h
    else:  # center
        x, y = (screen_w - new_w)//2, (screen_h - new_h)//2

    root.geometry(f"{new_w}x{new_h}+{x}+{y}")

    # 라벨에 이미지 표시
    label = tk.Label(root, image=tk_img, borderwidth=0, highlightthickness=0)
    label.image = tk_img
    label.pack()

    # 디버깅 메시지
    print(f"[popup_simulator.py] {popup_id} 팝업 표시 중...")

    # duration 지나면 닫고 프로그램 종료
    def close_and_exit():
        print(f"[popup_simulator.py] {popup_id} 팝업 종료.")
        root.destroy()
        sys.exit(0)  # 프로그램 완전 종료

    root.after(duration, close_and_exit)
    root.bind("<Escape>", lambda e: close_and_exit())
    
    return root

# 배민 팝업 함수들
def show_baemin_0A4T_popup():
    """배민 0A4T 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\baemin_0A4T.PNG",
        position="bottom-right",
        scale=1.2,
        duration=10000,
        popup_id="배민_0A4T"
    )

def show_baemin_0TRU_popup():
    """배민 0TRU 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\baemin_0TRU.PNG",
        position="bottom-right",
        scale=1.2,
        duration=10000,
        popup_id="배민_0TRU"
    )

def show_baemin_2IFQ_popup():
    """배민 2IFQ 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\baemin_2IFQ.PNG",
        position="bottom-right",
        scale=1.2,
        duration=10000,
        popup_id="배민_2IFQ"
    )

def show_baemin_36Z3_popup():
    """배민 36Z3 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\baemin_36Z3.PNG",
        position="bottom-right",
        scale=1.2,
        duration=10000,
        popup_id="배민_36Z3"
    )

def show_baemin_WQG8_popup():
    """배민 WQG8 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\baemin_WQG8.PNG",
        position="bottom-right",
        scale=1.2,
        duration=10000,
        popup_id="배민_WQG8"
    )

# 쿠팡 팝업 함수들
def show_coupang_0EYX7D_popup():
    """쿠팡 0EYX7D 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\coupang_0EYX7D.PNG",
        position="top-right",
        scale=1.2,
        duration=10000,
        popup_id="쿠팡_0EYX7D"
    )

def show_coupang_06DKSN_popup():
    """쿠팡 06DKSN 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\coupang_06DKSN.PNG",
        position="top-right",
        scale=1.2,
        duration=10000,
        popup_id="쿠팡_06DKSN"
    )

# 요기요 팝업 함수들
def show_yogiyo_5386_popup():
    """요기요 5386 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\yogiyo_5386.PNG",
        position="bottom-right",
        scale=1.2,
        duration=10000,
        popup_id="요기요_5386"
    )

def show_yogiyo_5388_popup():
    """요기요 5388 이미지 팝업 표시"""
    show_popup(
        r"C:\Users\Administrator\Desktop\testproject\template_image\yogiyo_5388.PNG",
        position="bottom-right",
        scale=1.2,
        duration=10000,
        popup_id="요기요_5388"
    )

if __name__ == "__main__":
    # 사용자 선택 인터페이스
    print("[popup_simulator.py] 팝업 시뮬레이터를 시작합니다.")
    print("[popup_simulator.py] ==========================================")
    print("[popup_simulator.py] [배민]")
    print("[popup_simulator.py]   1. 배민 0A4T")
    print("[popup_simulator.py]   2. 배민 0TRU")
    print("[popup_simulator.py]   3. 배민 2IFQ")
    print("[popup_simulator.py]   4. 배민 36Z3")
    print("[popup_simulator.py]   5. 배민 WQG8")
    print("[popup_simulator.py] [쿠팡]")
    print("[popup_simulator.py]   6. 쿠팡 0EYX7D")
    print("[popup_simulator.py]   7. 쿠팡 06DKSN")
    print("[popup_simulator.py] [요기요]")
    print("[popup_simulator.py]   8. 요기요 5386")
    print("[popup_simulator.py]   9. 요기요 5388")
    print("[popup_simulator.py] ==========================================")
    
    while True:
        try:
            choice = input("[popup_simulator.py] 선택하세요 (1-9): ").strip()
            
            main = tk.Tk()
            main.withdraw()
            
            if choice == "1":
                show_baemin_0A4T_popup()
            elif choice == "2":
                show_baemin_0TRU_popup()
            elif choice == "3":
                show_baemin_2IFQ_popup()
            elif choice == "4":
                show_baemin_36Z3_popup()
            elif choice == "5":
                show_baemin_WQG8_popup()
            elif choice == "6":
                show_coupang_0EYX7D_popup()
            elif choice == "7":
                show_coupang_06DKSN_popup()
            elif choice == "8":
                show_yogiyo_5386_popup()
            elif choice == "9":
                show_yogiyo_5388_popup()
            else:
                print("[popup_simulator.py] 잘못된 선택입니다. 1-9 중에서 선택하세요.")
                main.destroy()
                continue
            
            main.mainloop()
            break
        except KeyboardInterrupt:
            print("\n[popup_simulator.py] 프로그램을 종료합니다.")
            sys.exit(0)
        except Exception as e:
            print(f"[popup_simulator.py] 오류 발생: {e}")
            print("[popup_simulator.py] 다시 시도하세요.")
