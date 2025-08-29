import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageColor
import colorsys # Thư viện để chuyển đổi giữa các không gian màu RGB và HSV
import requests
from io import BytesIO


def remove_white_background(imgInput, threshold=240, softness=20):
    """
    Xoá nền trắng nhưng giữ viền mềm để tránh lốm đốm.
    threshold: ngưỡng coi là trắng (0-255)
    softness: dải chuyển tiếp alpha (0 = cứng, càng cao càng mượt)
    """
    img = imgInput.convert("RGBA")
    datas = img.getdata()

    new_data = []
    for r, g, b, a in datas:
        if r > threshold and g > threshold and b > threshold:
            # Tính khoảng cách tới trắng
            dist = max(r, g, b)
            # Tạo alpha mềm dựa trên độ sáng
            alpha = max(0, min(255, 255 - (dist - threshold) * (255 // max(1, softness))))
            new_data.append((255, 255, 255, alpha))
        else:
            new_data.append((r, g, b, a))

    img.putdata(new_data)
    return img

def change_color_and_sharpen(image_path,target_color="red",   upscale_factor=2):
    """
    Thay đổi màu, khử răng cưa và làm sắc nét ảnh.

    Args:
        image_path (str): Đường dẫn đến ảnh đầu vào.
        output_path (str): Đường dẫn để lưu ảnh kết quả.
        target_hue (float): Tông màu mục tiêu (0.0 đến 1.0).
        upscale_factor (int): Hệ số phóng to để khử răng cưa. Càng cao càng mịn nhưng xử lý lâu hơn.
    """
    response = requests.get(image_path)
    img = Image.open(BytesIO(response.content)).convert("RGBA")
    try:
          # --- XỬ LÝ target_color ---
        if isinstance(target_color, str):
            rgb = ImageColor.getrgb(target_color)   # hỗ trợ "red", "#ff0000"
        elif isinstance(target_color, tuple) and len(target_color) == 3:
            rgb = target_color
        else:
            raise ValueError("target_color phải là tên màu, mã hex, hoặc tuple RGB")
        target_hue, _, _ = colorsys.rgb_to_hsv(rgb[0]/255.0, rgb[1]/255.0, rgb[2]/255.0)
        # Mở ảnh và đảm bảo ảnh ở chế độ RGBA
        # img = Image.open(image_path).convert("RGBA")
        original_width, original_height = img.size

        # --- BƯỚC 1: PHÓNG TO ẢNH ĐỂ KHỬ RĂNG CƯA ---
        # Phóng to ảnh bằng thuật toán chất lượng cao để làm mịn các cạnh
        print(f"Phóng to ảnh lên {upscale_factor}x để xử lý...")
        large_img = img.resize(
            (original_width * upscale_factor, original_height * upscale_factor),
            resample=Image.Resampling.LANCZOS
        )
        
        large_width, large_height = large_img.size
        pixels = large_img.load()

        # --- BƯỚC 2: THAY ĐỔI MÀU SẮC TRÊN ẢNH LỚN ---
        print("Đang thay đổi màu sắc...")
        for x in range(large_width):
            for y in range(large_height):
                r, g, b, a = pixels[x, y]

                # Bỏ qua các pixel trong suốt hoặc gần trắng
                if a == 0 or (r > 240 and g > 240 and b > 240):
                    continue

                # Chuyển đổi từ RGB sang HSV
                h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)

                # Thay đổi màu sắc mà vẫn giữ lại chi tiết
                new_h = target_hue
                new_s = max(0.5, s) 
                new_v = v           # Giữ nguyên độ sáng gốc để bảo toàn chi tiết

                # Chuyển đổi từ HSV trở lại RGB
                new_r, new_g, new_b = colorsys.hsv_to_rgb(new_h, new_s, new_v)
                pixels[x, y] = (int(new_r * 255), int(new_g * 255), int(new_b * 255), a)

        # --- BƯỚC 3: LÀM SẮC NÉT (TÙY CHỌN) ---
        # Sử dụng UnsharpMask để kiểm soát độ sắc nét tốt hơn
        # radius: bán kính làm mờ, percent: độ mạnh, threshold: ngưỡng áp dụng
        sharpened_large_img = large_img.filter(ImageFilter.UnsharpMask(radius=1, percent=120, threshold=3))

        # --- BƯỚC 4: THU NHỎ ẢNH VỀ KÍCH THƯỚC GỐC ---
        # Quá trình này sẽ làm mịn (anti-alias) các cạnh đã được xử lý
        print("Thu nhỏ ảnh và làm mịn các cạnh...")
        final_img = sharpened_large_img.resize(
            (original_width, original_height),
            resample=Image.Resampling.LANCZOS
        )

        # Lưu ảnh kết quả
        # final_img.save(output_path)
        return final_img
        # final_img.show()

    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file tại '{image_path}'")
    except Exception as e:
        print(f"Đã xảy ra lỗi: {e}")

def combineOverlay(pil_img1, pil_img2):


    # Đọc 2 ảnh
    # img1 = cv2.imread(image1)       # ảnh nền (giữ nguyên)
    # img2 = cv2.imread(image2)    # ảnh cần chồng
    img1 = cv2.cvtColor(np.array(pil_img1.convert("RGBA")), cv2.COLOR_RGBA2BGRA)
    img2 = cv2.cvtColor(np.array(pil_img2.convert("RGBA")), cv2.COLOR_RGBA2BGRA)

    # Chọn 3 điểm mốc trên ảnh overlay (ảnh cần chồng)
    pts_img2 = np.float32([
        [200, 150],     # điểm 1
        [350, 150],    # điểm 2
        [200, 300]     # điểm 3
    ])

    # Chọn 3 điểm tương ứng trên ảnh nền (base)
    pts_img1 = np.float32([
        [50, 50],     # điểm 1
        [200, 50],    # điểm 2
        [50, 200]      # điểm 3 tương ứng
    ])

    # Tính ma trận biến đổi affine từ ảnh overlay sang ảnh nền
    matrix = cv2.getAffineTransform(pts_img2, pts_img1)

    # Lấy kích thước của ảnh nền để biến đổi ảnh cần chồng
    rows, cols, ch = img1.shape
    
    # Warp ảnh overlay theo ma trận affine
    aligned_img2 = cv2.warpAffine(img2, matrix, (cols, rows))

    # ---- Bắt đầu phần code xử lý bóng đen ----

    # 1. Tạo mặt nạ từ ảnh đã biến đổi
    # Chuyển ảnh đã biến đổi sang ảnh xám
    gray_aligned_img2 = cv2.cvtColor(aligned_img2, cv2.COLOR_BGR2GRAY)
    
    # Sử dụng threshold để tạo mask. Bất kỳ pixel nào không phải màu đen (giá trị > 1) sẽ trở thành màu trắng (255).
    # Mask này sẽ xác định vùng có nội dung của ảnh overlay.
    _, mask = cv2.threshold(gray_aligned_img2, 1, 255, cv2.THRESH_BINARY)
    
    # 2. Chồng ảnh bằng cách alpha blending có mask
    alpha = 0.5
    
    # a) Pha trộn hai ảnh như bình thường (lúc này vẫn có bóng đen)
    blended_temp = cv2.addWeighted(img1, 1 - alpha, aligned_img2, alpha, 0)
    
    # b) Lấy phần của ảnh đã pha trộn chỉ trong vùng có nội dung (dùng mask)
    blended_masked = cv2.bitwise_and(blended_temp, blended_temp, mask=mask)
    
    # c) Lấy phần ảnh nền ở những vùng không có nội dung (dùng mặt nạ ngược)
    bg_masked = cv2.bitwise_and(img1, img1, mask=cv2.bitwise_not(mask))
    
    # d) Cộng hai phần lại để tạo ra ảnh cuối cùng hoàn chỉnh
    final_result = cv2.add(blended_masked, bg_masked)

    # ---- Kết thúc phần code xử lý bóng đen ----

    # Hiển thị và lưu kết quả
    return Image.fromarray(cv2.cvtColor(final_result, cv2.COLOR_BGR2RGB))
    # cv2.imwrite("overlay_result_without_shadow.png", final_result)
    # # cv2.imshow("Final Result", final_result)
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()

def load_image_from_url(url):
    response = requests.get(url)
    return Image.open(BytesIO(response.content)).convert("RGBA")