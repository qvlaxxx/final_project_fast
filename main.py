from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

from app.database import init_db
from app.routers import user,order,admin

app = FastAPI()
templates = Jinja2Templates(directory="templates")

init_db()
app.include_router(user.router)
app.include_router(order.router)
app.include_router(admin.router)

@app.get("/")
def main_page(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")


@app.get("/healty_check")
def main_healhy_check():
    return {"message": "working"}