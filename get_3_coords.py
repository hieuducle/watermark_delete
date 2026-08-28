import cv2
import sys
import json

image_path = r"C:\Users\Administrator\Downloads\watermark_delete\1.jfif"
img = cv2.imread(image_path)

if img is None:
    print("Cannot load image.")
    sys.exit(1)

print("Vui long khoanh 3 vung logo (keo tha chuot). Khoanh xong 1 vung an SPACE hoac ENTER. Khi da khoanh du 3 vung, an phim ESC de luu.")
rois = cv2.selectROIs("Select 3 Logos (Press SPACE after each, ESC when done)", img, showCrosshair=True, fromCenter=False)
cv2.destroyAllWindows()

if len(rois) == 0:
    print("No regions selected.")
    sys.exit(1)

height, width, _ = img.shape
regions_data = []

for r in rois:
    x, y, w, h = int(r[0]), int(r[1]), int(r[2]), int(r[3])
    if w > 0 and h > 0:
        margin_right = width - (x + w)
        margin_bottom = height - (y + h)
        regions_data.append({
            "logo_width": w,
            "logo_height": h,
            "margin_right": margin_right,
            "margin_bottom": margin_bottom
        })

print("JSON_START")
print(json.dumps(regions_data))
print("JSON_END")
