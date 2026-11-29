#IMPORTS
from pydantic import BaseModel, Field as PydanticField
from sqlmodel import Field, SQLModel

#PRODDUCT TABLE & REQUEST SCHEMAS

#PRODUCT TABLE
class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    sku: str = Field(unique=True, index=True)
    category: str = Field(index=True)
    price: int = Field(default=0, ge =0)
    stock: int = Field(default=0, ge=0)
    reorder_level:int = Field(default=5,ge=0)

#NEW PRODUCT
class CreateProduct(SQLModel):
    name: str
    sku: str
    category: str
    price: int = Field(default=0, ge=0)
    stock: int = Field(default=0, ge=0)
    reorder_level: int = Field(default=5, ge=0)

#UPDATE PRODUCT
class UpdateProduct(SQLModel):
    name: str | None = None
    category: str | None = None
    price: int | None = Field(default=None, ge =0)
    reorder_level: int | None = Field(default=None, ge=0)

#ORDER & ORDER ITEM TABLES

#ORDER TABLE
class Order(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    customer_name: str
    status: str = Field(default="PLACED")
    

#ORDER ITEM TABLE
class OrderItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")
    quantity: int = Field(gt=0)
    price_at_purchase: int = Field(ge=0)

#ORDER REQUEST SCHEMAS

# SINGLE-ITEM ORDER
class OrderItemInput(BaseModel):
    product_id: int
    quantity: int = PydanticField(gt=0)

#MULTI-ITEM ORDER
class CreateOrder(BaseModel):
    customer_name: str
    items: list[OrderItemInput] = PydanticField(min_length=1)

