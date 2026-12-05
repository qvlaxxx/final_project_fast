import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

from app.database import init_db
from app.routers import user, order, admin
from app.tg_service.telegram_notify import start_bot # <-- Импортируем функцию запуска бота

# Эта функция запускает бота в фоне при старте сайта
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # Запускаем бота в фоновом режиме, чтобы он не блокировал сайт
    asyncio.create_task(start_bot()) 
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(user.router)
app.include_router(order.router)
app.include_router(admin.router)

@app.get("/")
def main_page(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")

@app.get("/healty_check")
def main_healy_check():
    return {"message": "working"}