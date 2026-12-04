from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class OrdersRole:
    WORKING = "working"
    FINISH = "finish"
    OPEN = "open"

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("Users.id"), nullable=False)
    master_id: Mapped[int | None] = mapped_column(ForeignKey("Users.id"), nullable=True)
    description: Mapped[str] = mapped_column(String(250), nullable=False)
    status: Mapped[str] = mapped_column(nullable=False,default=OrdersRole.OPEN)
    conclusion: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    subject: Mapped[str] = mapped_column(String(150), nullable=False)




