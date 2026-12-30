from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import database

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