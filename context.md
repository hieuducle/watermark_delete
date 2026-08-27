# Gemini Watermark Remover

## Mô tả Dự án
Đây là một ứng dụng Local Web App được xây dựng bằng Python (FastAPI) và HTML/CSS/JS (Vanilla). 
Ứng dụng cung cấp giao diện web cho phép người dùng kéo thả hàng loạt ảnh để xóa logo (watermark) của Gemini nằm ở góc dưới cùng bên phải.

## Cơ chế hoạt động
- **Frontend**: Giao diện HTML/CSS sử dụng phong cách Glassmorphism. Hỗ trợ người dùng chọn nhiều file ảnh qua thẻ `<input type="file" multiple>` hoặc kéo thả trực tiếp, sau đó gửi HTTP POST request chứa dữ liệu ảnh dưới dạng FormData lên server.
- **Backend**: API `/upload` xây dựng bằng FastAPI tiếp nhận nhiều tệp tin cùng lúc.
- **Xử lý Ảnh**: Sử dụng thư viện `opencv-python` (cv2). 
  - Ảnh được load vào bộ nhớ thông qua `cv2.imdecode` để tránh ghi file tạm ra đĩa cứng.
  - Sử dụng thuật toán Inpainting (`cv2.INPAINT_TELEA`) với mặt nạ (mask) đã được định vị cố định tại góc dưới bên phải (tương ứng vị trí logo Gemini). Thuật toán này sử dụng các điểm ảnh viền để nội suy lấp đầy vùng chọn một cách mượt mà.
- **Trả kết quả**: Các ảnh sau khi xóa logo được mã hóa lại và ghi thẳng vào một bộ nhớ đệm (in-memory ZIP archive) bằng thư viện `zipfile`, sau đó trả về trực tiếp (StreamingResponse) file `processed_images.zip` cho client tải xuống.

## Yêu cầu Cấu hình & Tối ưu (Dành cho máy yếu)
- **VGA (Card màn hình)**: Hoàn toàn không yêu cầu. Thuật toán xử lý nội suy (Inpainting) chạy hoàn toàn trên CPU bằng toán học cơ bản, không phải mô hình AI Deep Learning nặng nề nên xử lý rất nhanh (<0.1s mỗi ảnh).
- **RAM**: Do cơ chế đọc ảnh và nén file ZIP diễn ra 100% trong bộ nhớ RAM (để tránh rác ổ cứng), nên việc ngốn RAM phụ thuộc vào số lượng ảnh bạn upload một lần.
- **Mẹo tối ưu**: Nếu máy tính có cấu hình yếu (4GB - 8GB RAM), nên chia nhỏ số lượng ảnh mỗi lần xử lý (khoảng 50 - 100 ảnh mỗi lượt). Tránh upload cùng lúc hàng ngàn tấm ảnh dung lượng cao vì file ZIP phình to trong RAM sẽ gây đơ máy hoặc tràn bộ nhớ.

## Cấu trúc thư mục
- `app.py`: Chứa mã nguồn khởi tạo server FastAPI và xử lý logic OpenCV.
- `static/index.html`: Chứa giao diện người dùng (UI).
- `requirements.txt`: Các thư viện Python cần thiết.
- `coords.txt`: Tệp tin phụ lưu giữ tọa độ đã lấy được từ script `get_coords.py`.

## Cách khởi chạy
1. Cài đặt các thư viện cần thiết:
   `py -m pip install -r requirements.txt`
2. Bật server:
   `py -m uvicorn app:app --reload`
3. Mở trình duyệt và truy cập `http://localhost:8000`
