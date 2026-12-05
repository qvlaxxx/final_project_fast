from fastapi import APIRouter, Depends, HTTPException, status, Request, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates # pip install jinja2
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from pydantic import EmailStr
from urllib.parse import urlencode
import secrets
from datetime import datetime, timedelta, timezone
from app.models.telegram_token import TelegramLinkToken
from app.schemas.dependencies import get_current_user
from app.database import get_db
from app.models.user import User, UserRole
from app.security import hash_password, check_hashed_password, decode_access_token, create_access_token
router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/register")
def register_get(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


@router.post("/register")
def register(
    request: Request,
    phone: str = Form(...),
    full_name: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    existing = db.scalar(select(User).where(User.phone == phone))
    if existing:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "такий телефон вже зайнятий"},
            status_code=400,
        )
    user = User(phone=phone, full_name=full_name, hashed_password=hash_password(password))
    db.add(user)
    db.commit()
    return RedirectResponse("/login", status_code=303)


@router.get("/login")
async def login_get(
    request: Request,
    error: str | None = Query(None),
    notification: str | None = Query(None),
    ):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "error": error,
            "notification": notification
        }
    )

@router.post("/login")
def login_user(
    request: Request,
    phone: str = Form(..., max_length=20),
    password: str = Form(..., max_length=50),
    db: Session = Depends(get_db),
):
    user = db.scalar(select(User).where(User.phone == phone.strip()))
    if not user or not check_hashed_password(password, user.hashed_password):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Неверный телефон или пароль"},
            status_code=400,
        )

    response = RedirectResponse("/orders", status_code=303)
    response.set_cookie(
        key="access_token",
        value=create_access_token(user.id),
        httponly=True,
        max_age=60 * 5,
    )
    return response

@router.get("/profile")
def profile_page(
    request: Request, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Генерируем случайный токен
    token_str = secrets.token_urlsafe(16)
    
    # Сохраняем в базу (живет 15 минут)
    link_token = TelegramLinkToken(
        token=token_str,
        user_id=current_user.id,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=15)
    )
    db.add(link_token)
    db.commit()
    
    return templates.TemplateResponse(
        request=request, 
        name="profile.html", 
        context={"current_user": current_user, "token": token_str}
    )