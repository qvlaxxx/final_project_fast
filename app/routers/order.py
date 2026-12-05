from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import APIRouter, Depends, HTTPException, Request, Form, BackgroundTasks
from app.tg_service.telegram_notify import nofity_ticket_status_changes # <--- Добавляем это
from app.schemas.dependencies import master_require, user_require, get_current_user
from app.database import get_db
from app.models.user import User, UserRole
from app.models.order import Order, OrdersRole

router = APIRouter(prefix="/orders", tags=["orders"])

templates = Jinja2Templates(directory="templates")


@router.get("/")
def all_orders_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role == UserRole.MASTER:
        all_orders = db.scalars(
            select(Order).where(Order.status == OrdersRole.OPEN)
        ).all()
    elif current_user.role == UserRole.CLIENT:
        all_orders = db.scalars(
            select(Order).where(Order.client_id == current_user.id)
        ).all()
    else:
        all_orders = db.scalars(select(Order)).all()

    return templates.TemplateResponse(
        request=request,
        name="all_orders.html",
        context={
            "title": "Orders",
            "orders": all_orders,
            "current_user": current_user,
        },
    )

@router.post("/create")
def order_create(
    description: str = Form(...),
    subject: str = Form(...),       
    db: Session = Depends(get_db),
    current_user: User = Depends(user_require),
):
    new_order = Order(description=description, client_id=current_user.id, subject=subject)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return RedirectResponse(f"/orders/{new_order.id}", status_code=303)

@router.get("/create")
def create_order_get(
    request: Request,
    current_user: User = Depends(user_require), 
    
):
    return templates.TemplateResponse(
        request=request,
        name="create_order.html", 
        context={"current_user": current_user}
    )

@router.post("/{order_id}/assign")
def assign_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(master_require),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(404, "Замовлення не знайдено")
    if order.status != OrdersRole.OPEN:
        raise HTTPException(400, "Замовлення вже не відкрите")
        
    order.master_id = current_user.id
    order.status = OrdersRole.WORKING
    db.commit()

    client = db.get(User, order.client_id)
    if client and client.telegram_tokens:
        background_tasks.add_task(
            nofity_ticket_status_changes,
            client.telegram_id,
            order.id,
            order.subject,
            OrdersRole.OPEN,
            OrdersRole.WORKING
        )

    return RedirectResponse(f"/orders/{order_id}", status_code=303)

@router.post("/{order_id}/close")
def close_order(
    order_id: int,
    conclusion: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(master_require),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(404, "Замовлення не знайдено")
    if order.master_id != current_user.id:
        raise HTTPException(403, "Ви не є виконавцем цього замовлення")
    if order.status != OrdersRole.WORKING:
        raise HTTPException(400, "Замовлення не в роботі")
        
    order.conclusion = conclusion
    order.status = OrdersRole.FINISH
    db.commit()
    client = db.get(User, order.client_id)
    if client and client.telegram_tokens:
        background_tasks.add_task(
            nofity_ticket_status_changes,
            client.telegram_id,
            order.id,
            order.subject,
            OrdersRole.WORKING,
            OrdersRole.FINISH
        )
    return RedirectResponse(f"/orders/{order_id}", status_code=303)

@router.get("/{order_id}")
def id_order(
    order_id: int, 
    request: Request, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Замовлення не знайдено")
        
    if current_user.role == UserRole.CLIENT and order.client_id != current_user.id:
        raise HTTPException(status_code=403, detail="Це не ваше замовлення")

    can_see_conclusion = (
        current_user.role == UserRole.CLIENT 
        and order.client_id == current_user.id 
        and order.status == OrdersRole.FINISH
    )

    return templates.TemplateResponse(
        request=request,
        name="detail_orders.html",
        context={
            "order": order,
            "current_user": current_user,
            "can_see_conclusion": can_see_conclusion,
        },
    )