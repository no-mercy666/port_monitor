from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from export_excel import export_history

from ultralytics import YOLO

from sqlalchemy.orm import Session

import shutil
import time
import os

from database import SessionLocal
from models import RequestHistory

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

model = YOLO("yolov8n.pt")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request
        }
    )


@app.post("/process", response_class=HTMLResponse)
async def process_image(
        request: Request,
        image: UploadFile = File(...)
):
    upload_path = f"static/uploads/{image.filename}"

    with open(upload_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    start_time = time.time()

    results = model(upload_path)

    ships_count = 0

    for box in results[0].boxes:
        cls = int(box.cls[0])

        if model.names[cls] == "boat":
            ships_count += 1

    process_time = round(time.time() - start_time, 3)

    result_path = f"static/results/result_{image.filename}"

    results[0].save(filename=result_path)

    db: Session = SessionLocal()

    history = RequestHistory(
        filename=image.filename,
        ships_count=ships_count,
        process_time=str(process_time)
    )

    db.add(history)
    db.commit()
    db.close()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "ships_count": ships_count,
            "process_time": process_time,
            "result_image": "/" + result_path
        }
    )

@app.get("/export")
async def export_excel():

    export_history()

    return FileResponse(
        path="report.xlsx",
        filename="report.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
