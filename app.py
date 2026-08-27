import os
import cv2
import numpy as np
import io
import zipfile
import json
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from typing import List

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload")
async def process_images(
    files: List[UploadFile] = File(...),
    regions: str = Form(...)
):
    try:
        parsed_regions = json.loads(regions)
    except Exception:
        parsed_regions = []

    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
        for file in files:
            contents = await file.read()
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
