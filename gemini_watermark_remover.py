import cv2
import numpy as np
import argparse
import os

def remove_gemini_watermark(input_path, output_path):
    # Đọc ảnh gốc
    img = cv2.imread(input_path)
    if img is None:
        print(f"Lỗi: Không thể đọc ảnh từ {input_path}")
        return

    height, width, _ = img.shape
    
    # Tạo một bức ảnh đen (mask) cùng kích thước với ảnh gốc
    mask = np.zeros((height, width), dtype=np.uint8)

    # THIẾT LẬP TỌA ĐỘ CỦA LOGO GEMINI (Cần tinh chỉnh cho chính xác)
    # Ví dụ: Logo Gemini thường nằm ở góc dưới cùng bên phải.
    # Giả sử logo có kích thước rộng 150px, cao 50px và cách góc dưới phải 10px.
    # Bạn cần đo chính xác trên 1 ảnh mẫu để điền thông số chuẩn vào đây.
    
    logo_width = 59
    logo_height = 57
    margin_right = 68
    margin_bottom = 68


    # Tính toán tọa độ x, y
    x1 = width - logo_width - margin_right
    y1 = height - logo_height - margin_bottom
    x2 = width - margin_right
    y2 = height - margin_bottom

    # Vẽ một hình chữ nhật màu trắng (255) lên vùng chứa logo trên mask
    cv2.rectangle(mask, (x1, y1), (x2, y2), 255, -1)

    # Sử dụng thuật toán Inpainting để điền khuyết vùng logo
    # Có 2 lựa chọn thuật toán truyền thống: 
    # cv2.INPAINT_TELEA hoặc cv2.INPAINT_NS (Navier-Stokes)
    # Bán kính inpaint (inpaintRadius) khoảng 3-5 thường cho kết quả tốt
    result = cv2.inpaint(img, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)

    # Lưu ảnh kết quả
    cv2.imwrite(output_path, result)
    print(f"Đã xử lý xong và lưu tại: {output_path}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Xóa watermark Gemini bằng mask tĩnh')
    parser.add_argument('-i', '--input', required=True, help='Đường dẫn ảnh đầu vào')
    parser.add_argument('-o', '--output', required=True, help='Đường dẫn ảnh đầu ra')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print("File ảnh đầu vào không tồn tại!")
    else:
        remove_gemini_watermark(args.input, args.output)
