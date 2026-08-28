import os
import cv2
import numpy as np
import io
import zipfile
import json
import tempfile
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from typing import List
from moviepy import VideoFileClip
from PIL import Image

simple_lama = None

def get_lama():
    global simple_lama
    if simple_lama is None:
        from simple_lama_inpainting import SimpleLama
        simple_lama = SimpleLama()
    return simple_lama

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload")
async def process_images(
    files: List[UploadFile] = File(...),
    regions: str = Form(...),
    engine: str = Form("opencv")
):
    try:
        parsed_regions = json.loads(regions)
    except Exception:
        parsed_regions = []

    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
        for file in files:
            contents = await file.read()
            
            if file.content_type and file.content_type.startswith('video/'):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_in:
                    tmp_in.write(contents)
                    tmp_in_path = tmp_in.name
                
                clip = VideoFileClip(tmp_in_path)
                
                def process_frame(frame):
                    h_frame, w_frame, _ = frame.shape
                    mask = np.zeros((h_frame, w_frame), dtype=np.uint8)
                    for region in parsed_regions:
                        x = int(region.get('x', 0))
                        y = int(region.get('y', 0))
                        w = int(region.get('w', 0))
                        h = int(region.get('h', 0))
                        if w > 0 and h > 0:
                            cv2.rectangle(mask, (x, y), (x + w, y + h), 255, -1)
                    if cv2.countNonZero(mask) > 0:
                        if engine == 'lama':
                            lama = get_lama()
                            pil_img = Image.fromarray(frame)
                            pil_mask = Image.fromarray(mask).convert('L')
                            result_img = lama(pil_img, pil_mask)
                            result = np.array(result_img)
                        else:
                            result = cv2.inpaint(frame, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
                    else:
                        result = frame
                    return result
                
                new_clip = clip.image_transform(process_frame)
                
                tmp_out_path = tmp_in_path.replace(".mp4", "_out.mp4")
                new_clip.write_videofile(tmp_out_path, codec="libx264", audio_codec="aac", logger=None)
                
                clip.close()
                new_clip.close()
                
                with open(tmp_out_path, "rb") as f:
                    processed_video_bytes = f.read()
                    
                filename = f"processed_{file.filename}"
                zip_file.writestr(filename, processed_video_bytes)
                
                os.remove(tmp_in_path)
                os.remove(tmp_out_path)
            else:
                nparr = np.frombuffer(contents, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if img is not None:
                    height, width, _ = img.shape
                    mask = np.zeros((height, width), dtype=np.uint8)
                    
                    # Lặp qua tất cả các vùng chọn và vẽ lên mask
                    for region in parsed_regions:
                        x = int(region.get('x', 0))
                        y = int(region.get('y', 0))
                        w = int(region.get('w', 0))
                        h = int(region.get('h', 0))
                        if w > 0 and h > 0:
                            cv2.rectangle(mask, (x, y), (x + w, y + h), 255, -1)
                    
                    # Inpainting nếu có vùng chọn
                    if cv2.countNonZero(mask) > 0:
                        if engine == 'lama':
                            lama = get_lama()
                            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                            pil_img = Image.fromarray(img_rgb)
                            pil_mask = Image.fromarray(mask).convert('L')
                            result_img = lama(pil_img, pil_mask)
                            result_rgb = np.array(result_img)
                            result = cv2.cvtColor(result_rgb, cv2.COLOR_RGB2BGR)
                        else:
                            result = cv2.inpaint(img, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
                    else:
                        result = img
                    
                    success, encoded_image = cv2.imencode(".jpg", result)
                    if success:
                        filename = f"processed_{file.filename}"
                        zip_file.writestr(filename, encoded_image.tobytes())
                    
    zip_buffer.seek(0)
    
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=processed_images.zip"}
    )
