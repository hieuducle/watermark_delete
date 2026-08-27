import cv2
import sys

image_path = r"C:\Users\Administrator\Downloads\1\a.jpeg"
img = cv2.imread(image_path)

if img is None:
    print("Cannot load image.")
    sys.exit()

r = cv2.selectROI("Select Logo", img, showCrosshair=True, fromCenter=False)
x, y, w, h = int(r[0]), int(r[1]), int(r[2]), int(r[3])

if w > 0 and h > 0:
    height, width, _ = img.shape
    margin_right = width - (x + w)
    margin_bottom = height - (y + h)
    
    with open("coords.txt", "w", encoding="utf-8") as f:
        f.write(f"logo_width = {w}\n")
        f.write(f"logo_height = {h}\n")
        f.write(f"margin_right = {margin_right}\n")
        f.write(f"margin_bottom = {margin_bottom}\n")
    print("Coordinates saved to coords.txt!")
else:
    print("No region selected.")

cv2.destroyAllWindows()
