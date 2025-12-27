"""
좌표 미세 조정 GUI
OCR 결과 좌표를 사용자가 직접 드래그하여 미세 조정할 수 있는 인터페이스
"""

import tkinter as tk
from PIL import Image, ImageTk
import os


class CoordinateAdjuster:
    def __init__(self, image_path, coordinates_dict, app_type=None):
        """
        Args:
            image_path: 원본 이미지 경로
            coordinates_dict: 좌표 딕셔너리 (예: {"거절": (86, 276), "수락": (266, 276)})
            app_type: 앱 타입 ("배민" 또는 "쿠팡")
        """
        self.image_path = image_path
        self.coordinates_dict = coordinates_dict.copy()  # 원본 보존
        self.app_type = app_type
        
        # tkinter 루트 생성
        self.root = tk.Tk()
        self.root.title("좌표 미세 조정")
        
        # 이미지 로드
        self.original_image = Image.open(image_path)
        self.image_width, self.image_height = self.original_image.size
        
        # 캔버스 생성
        self.canvas = tk.Canvas(
            self.root,
            width=self.image_width,
            height=self.image_height,
            scrollregion=(0, 0, self.image_width, self.image_height)
        )
        self.canvas.pack()
        
        # 이미지 표시
        self.tk_image = ImageTk.PhotoImage(self.original_image)
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_image)
        
        # 점과 라벨 저장용
        self.points = {}  # {key: (circle_id, label_id, text_id)}
        self.dragging = None  # 현재 드래그 중인 점의 key
        
        # 점 생성
        self.create_points()
        
        # 이벤트 바인딩
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        
        # 저장 버튼
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        save_button = tk.Button(
            button_frame,
            text="저장",
            command=self.save_coordinates,
            bg="green",
            fg="white",
            font=("맑은 고딕", 12),
            padx=20,
            pady=5
        )
        save_button.pack(side=tk.LEFT, padx=5)
        
        cancel_button = tk.Button(
            button_frame,
            text="취소",
            command=self.cancel,
            bg="red",
            fg="white",
            font=("맑은 고딕", 12),
            padx=20,
            pady=5
        )
        cancel_button.pack(side=tk.LEFT, padx=5)
        
        # 조정된 좌표 저장
        self.adjusted_coordinates = None
        
    def create_points(self):
        """각 좌표에 대해 드래그 가능한 점과 라벨 생성"""
        point_radius = 8
        label_offset_x = 15
        label_offset_y = -15
        
        for key, (x, y) in self.coordinates_dict.items():
            # 점 그리기 (원형)
            circle_id = self.canvas.create_oval(
                x - point_radius,
                y - point_radius,
                x + point_radius,
                y + point_radius,
                fill="blue",
                outline="white",
                width=2,
                tags=(f"point_{key}", "draggable")
            )
            
            # 좌표 텍스트 라벨
            coord_text = f"({x}, {y})"
            text_id = self.canvas.create_text(
                x + label_offset_x,
                y + label_offset_y,
                text=coord_text,
                fill="yellow",
                font=("맑은 고딕", 10, "bold"),
                tags=(f"label_{key}", "draggable")
            )
            
            # 배경 사각형 (가독성 향상)
            bbox = self.canvas.bbox(text_id)
            label_id = self.canvas.create_rectangle(
                bbox[0] - 2,
                bbox[1] - 2,
                bbox[2] + 2,
                bbox[3] + 2,
                fill="black",
                outline="yellow",
                width=1,
                tags=(f"bg_{key}", "draggable")
            )
            
            # 배경을 텍스트 뒤로 이동
            self.canvas.tag_lower(label_id, text_id)
            
            # 저장
            self.points[key] = (circle_id, label_id, text_id)
            
    def on_click(self, event):
        """마우스 클릭 이벤트"""
        # 클릭한 위치에서 가장 가까운 점 찾기
        clicked_items = self.canvas.find_closest(event.x, event.y)
        
        if clicked_items:
            item_id = clicked_items[0]
            tags = self.canvas.gettags(item_id)
            
            # draggable 태그가 있는지 확인
            if "draggable" in tags:
                # 어떤 점인지 찾기
                for key, (circle_id, label_id, text_id) in self.points.items():
                    if item_id in (circle_id, label_id, text_id):
                        self.dragging = key
                        break
                        
    def on_drag(self, event):
        """마우스 드래그 이벤트"""
        if self.dragging is None:
            return
            
        # 캔버스 범위 내로 제한
        x = max(0, min(event.x, self.image_width))
        y = max(0, min(event.y, self.image_height))
        
        # 좌표 업데이트
        self.coordinates_dict[self.dragging] = (x, y)
        
        # 점과 라벨 이동
        circle_id, label_id, text_id = self.points[self.dragging]
        point_radius = 8
        label_offset_x = 15
        label_offset_y = -15
        
        # 점 이동
        self.canvas.coords(
            circle_id,
            x - point_radius,
            y - point_radius,
            x + point_radius,
            y + point_radius
        )
        
        # 좌표 텍스트 업데이트
        coord_text = f"({x}, {y})"
        self.canvas.coords(text_id, x + label_offset_x, y + label_offset_y)
        self.canvas.itemconfig(text_id, text=coord_text)
        
        # 배경 사각형 업데이트
        bbox = self.canvas.bbox(text_id)
        self.canvas.coords(
            label_id,
            bbox[0] - 2,
            bbox[1] - 2,
            bbox[2] + 2,
            bbox[3] + 2
        )
        
    def on_release(self, event):
        """마우스 릴리즈 이벤트"""
        self.dragging = None
        
    def save_coordinates(self):
        """조정된 좌표 저장"""
        self.adjusted_coordinates = self.coordinates_dict.copy()
        print("[coordinate_adjuster.py] 조정된 좌표 저장:")
        for key, (x, y) in self.adjusted_coordinates.items():
            print(f"[coordinate_adjuster.py]   {key}: ({x}, {y})")
        self.root.quit()
        
    def cancel(self):
        """취소"""
        self.adjusted_coordinates = None
        self.root.quit()
        
    def run(self):
        """GUI 실행 및 조정된 좌표 반환"""
        self.root.mainloop()
        self.root.destroy()
        return self.adjusted_coordinates


def adjust_coordinates(image_path, coordinates_dict, app_type=None):
    """
    좌표 미세 조정 GUI 실행
    
    Args:
        image_path: 원본 이미지 경로
        coordinates_dict: 좌표 딕셔너리 (예: {"거절": (86, 276), "수락": (266, 276)})
        app_type: 앱 타입 ("배민" 또는 "쿠팡")
    
    Returns:
        dict: 조정된 좌표 딕셔너리 (취소 시 None)
    """
    adjuster = CoordinateAdjuster(image_path, coordinates_dict, app_type)
    return adjuster.run()


if __name__ == "__main__":
    # 테스트용
    test_image = r"C:\Users\Administrator\Desktop\testproject\results\popup_capture.png"
    test_coords = {
        "거절": (86, 276),
        "수락": (266, 276),
        "-5": (48, 184),
        "+5": (306, 186)
    }
    
    result = adjust_coordinates(test_image, test_coords, "쿠팡")
    if result:
        print("\n최종 조정된 좌표:")
        for key, (x, y) in result.items():
            print(f"  {key}: ({x}, {y})")
    else:
        print("\n취소되었습니다.")

