from pydantic import BaseModel, Field, ConfigDict


class OrderCreate(BaseModel):
    description: str = Field(min_length=3, max_length=250)
class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    client_id: int
    master_id: int | None
    description: str
    status: str
    conclusion: str | None