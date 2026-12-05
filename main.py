from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles  # <--- ДОБАВЬ ЭТОТ ИМПОРТ

from app.database import init_db
from app.routers import user, order, admin

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static") # <--- ДОБАВЬ ЭТУ СТРОКУ
templates = Jinja2Templates(directory="templates")

init_db()
app.include_router(user.router)
app.include_router(order.router)
app.include_router(admin.router)

@app.get("/")
def main_page(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")

@app.get("/healty_check")
def main_healy_check():
    return {"message": "working"}