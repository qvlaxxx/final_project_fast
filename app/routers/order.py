from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates # pip install jinja2
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from schemas.dependencies import master_require, user_require, admin_require, get_current_user
from app.database import get_db
from app.models.user import Order, OrderStatus

router = APIRouter(prefix="/orders", tags=["orders"])

templates = Jinja2Templates(directory="templates")

@router.get("/")
def all_orders_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(master_require),
):
    all_orders = db.scalars(
        select(Order).where(Order.status == OrderStatus.PENDING)
    ).all()
    return templates.TemplateResponse(
        request=request,
        name="order.html",
        context={
            "title": "Order",
            "orders": all_orders,
            "current_user": current_user,
        },
    )

@router.get("/orders/{order_id}")
def id_order(request: Request, db:Session = Depends(get_db)):
    Order = db.get(Order,id_order)
    if not Order:
            raise ValueError("не знайдено")
    return templates.TemplateResponse(
    request=request,
    name="detail_orders.html",
    context={
        "title": "Order",
    }
    return Order
)

@router.get("orders/create")
def order_create(request: Request, db:Session = Depends(get_db)):
    new_order =  Order(**Order.model_dump())
    db.add(new_order)
    db.commit()
    db.refresh(Order)
    return new_order
