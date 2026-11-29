#IMPORTS
from fastapi import APIRouter , HTTPException , status
from sqlmodel import select

from src.database import SessionDep
from src.schemas.product_schema import(
    CreateOrder,
    CreateProduct,
    Order,
    OrderItem,
    Product,
    UpdateProduct
)

#GROUP ALL PRODUCTS AND ORDER ENDPOINTS
product_router = APIRouter(prefix="/products", tags=["Products & Orders"])

#READ ENDPOINTS

#LIST PRODUCTS
@product_router.get("/", response_model=list[Product])
def get_products(
    session: SessionDep,
    product_id: int | None = None,
    category: str | None = None,
):
    if product_id is not None:
        product = session.get(Product, product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error":f"Product ID {product_id} not found"},
            )
        return [product]

    statement = select(Product)
    if category is not None:
        statement = statement.where(Product.category == category)

    return session.exec(statement).all()

#ALL PRODUCTS BELOW THEIR reorder_level
@product_router.get("/low-stock", response_model=list[Product])
def get_low_stock_products(session: SessionDep):
    statement = select(Product).where(Product.stock <= Product.reorder_level)
    return session.exec(statement).all()

#PRODUCT BY ID
@product_router.get("/{product_id}", response_model = Product)
def get_one_product(product_id: int, session: SessionDep):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": f"Product ID {product_id} not found"},
        )
    return product

#ADDING NEW PRODUCT
@product_router.post("/create", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(payload: CreateProduct, session: SessionDep):
    existing = session.exec(
        select(Product).where(Product.sku == payload.sku)
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": f"SKU '{payload.sku}' already exists"}
        )

    new_product = Product.model_validate(payload)
    session.add(new_product)
    session.commit()
    session.refresh(new_product)
    return new_product

#UPDATING PRODUCT
@product_router.put("/update/{product_id}", response_model=Product)
def update_product(
    product_id: int,
    payload: UpdateProduct,
    session: SessionDep
):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": f"Product ID {product_id} not found"}
        )
    
    updates = payload.model_dump(exclude_unset=True)
    for key , value in updates.items():
        setattr(product, key , value)

    session.add(product)
    session.commit()
    session.refresh(product)
    return product

#DELETING A PRODUCT BY ID
@product_router.delete("/delete/{product_id}")
def delete_product(product_id: int, session: SessionDep):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error":f"Product ID {product_id} not found"}
        )

    session.delete(product)
    session.commit()
    return{"message":"Product deleted successfully", "deleted_id": product_id}

#ORDER PLACEMENT & STOCK DEDUCTION

@product_router.post("/orders", status_code=status.HTTP_201_CREATED)
def place_order(payload: CreateOrder, session: SessionDep):
    try:
        new_order = Order(customer_name=payload.customer_name, status="PLACED")
        session.add(new_order)
        session.flush()

        total_amount = 0
        line_items_summary = []

        # Validate availability and deduct stock for every requested item
        for item in payload.items:
            product = session.get(Product, item.product_id)
            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail={"error": f"Product ID {item.product_id} not found"},
                )

            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "error": (
                            f"Insufficient stock for '{product.name}' "
                            f"(available: {product.stock}, requested: {item.quantity})"
                        )
                    },
                )

            # Deduct ordered quantity and record the  price at purchase time
            product.stock -= item.quantity
            line_total = product.price * item.quantity
            total_amount += line_total

            order_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=item.quantity,
                price_at_purchase=product.price,
            )
            session.add(product)
            session.add(order_item)

            line_items_summary.append(
                {
                    "product_id": product.id,
                    "product_name": product.name,
                    "quantity": item.quantity,
                    "unit_price": product.price,
                    "line_total": line_total,
                }
            )

        # Save all order items and stock deductions together
        session.commit()
        session.refresh(new_order)

        return {
            "message": "Order placed successfully",
            "order_id": new_order.id,
            "customer_name": new_order.customer_name,
            "status": new_order.status,
            "total_amount": total_amount,
            "items": line_items_summary,
        }
    except HTTPException:
        # Undo any partial stock deductions 
        session.rollback()
        raise