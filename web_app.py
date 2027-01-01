from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import database
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Form, HTTPException, Header
from pydantic import BaseModel, Field

load_dotenv()
IOT_API_KEY = os.getenv("IOT_API_KEY")

class SensorPayload(BaseModel):
    device_id: str = Field(..., min_length=1, max_length=50)
    temperature: float = Field(..., ge=-40.0, le=100.0)
    humidity: float = Field(..., ge=0.0, le=100.0)

app = FastAPI(title="Smart Assistant Dashboard")
templates = Jinja2Templates(directory="templates")

database.init_db()

@app.get("/", response_class=HTMLResponse)
def halaman_dashboard(request: Request):
    orders = database.ambil_semua_pesanan()
    ringkasan = {
        "total": len(orders),
        "menunggu": sum(1 for o in orders if o["status"] == "Menunggu Kedatangan"),
        "diproses": sum(1 for o in orders if o["status"] == "Sedang Dikerjakan"),
        "siap": sum(1 for o in orders if o["status"] == "Siap Diambil"),
    }
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "orders": orders,
            "ringkasan": ringkasan,
            "daftar_status": database.STATUS_VALID,
        },
    )

@app.post("/orders/{order_id}/status")
def ubah_status(order_id: int, status_baru: str = Form(...)):
    if status_baru not in database.STATUS_VALID:
        raise HTTPException(status_code=400, detail="Status tidak valid")

    if not database.ubah_status_pesanan(order_id, status_baru):
        raise HTTPException(status_code=404, detail="Tiket tidak ditemukan")

    return RedirectResponse(url="/", status_code=303)

@app.post("/api/sensor", status_code=201)
def terima_data_sensor(payload: SensorPayload, x_api_key: str = Header(...)):
    if not IOT_API_KEY or x_api_key != IOT_API_KEY:
        raise HTTPException(status_code=401, detail="API Key IoT tidak valid")

    reading_id = database.simpan_data_sensor(
        payload.device_id, payload.temperature, payload.humidity
    )
    status_suhu = "BAHAYA" if payload.temperature > 35.0 else "NORMAL"
    return {
        "id": reading_id,
        "device_id": payload.device_id,
        "temperature": payload.temperature,
        "humidity": payload.humidity,
        "status": status_suhu,
    }

@app.get("/api/sensor/latest")
def ambil_sensor_terbaru(limit: int = 20):
    limit = max(1, min(limit, 100))
    return {"data": database.ambil_data_sensor_terbaru(limit)}