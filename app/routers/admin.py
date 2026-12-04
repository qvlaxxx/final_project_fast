from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.dependencies import admin_require

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="templates")

@router.get("/users")
def users_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_require),
):
    users = db.scalars(select(User)).all()
    return templates.TemplateResponse(
        request=request, 
        name="admin_users.html", 
        context={"users": users, "current_user": current_user}
    )

@router.post("/set-role/{user_id}")
def set_role(
    user_id: int,
    role: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_require),
):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "Користувача не знайдено")
    if role not in (UserRole.CLIENT, UserRole.MASTER, UserRole.ADMIN):
        raise HTTPException(400, "Невалідна роль")
    u.role = role
    db.commit()
    return RedirectResponse("/admin/users", status_code=303)