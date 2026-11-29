"""Seed initial sample products and orders when the database is empty."""

from sqlmodel import Session, select

from src.database import engine
from src.schemas.product_schema import Order, OrderItem, Product

SAMPLE_PRODUCTS: list[dict] = [
    # Electronics
    {"name": "Wireless Mouse", "sku": "ELEC-101", "category": "Electronics", "price": 799, "stock": 42, "reorder_level": 10},
    {"name": "Mechanical Keyboard", "sku": "ELEC-102", "category": "Electronics", "price": 2499, "stock": 18, "reorder_level": 5},
    {"name": "USB-C Hub (7-in-1)", "sku": "ELEC-103", "category": "Electronics", "price": 1499, "stock": 4, "reorder_level": 8},
    {"name": "27-inch IPS Monitor", "sku": "ELEC-104", "category": "Electronics", "price": 14999, "stock": 3, "reorder_level": 5},
    {"name": "Noise-Cancelling Headphones", "sku": "ELEC-105", "category": "Electronics", "price": 3999, "stock": 0, "reorder_level": 5},
    # Accessories
    {"name": "Braided USB-C Cable (2m)", "sku": "ACC-201", "category": "Accessories", "price": 399, "stock": 75, "reorder_level": 15},
    {"name": "Laptop Stand (Aluminum)", "sku": "ACC-202", "category": "Accessories", "price": 1299, "stock": 22, "reorder_level": 6},
    {"name": "Desk Mat (XL)", "sku": "ACC-203", "category": "Accessories", "price": 599, "stock": 5, "reorder_level": 5},
    {"name": "Webcam Privacy Cover (3-Pack)", "sku": "ACC-204", "category": "Accessories", "price": 199, "stock": 60, "reorder_level": 12},
    # Stationery
    {"name": "Hardcover Ruled Notebook", "sku": "STAT-301", "category": "Stationery", "price": 249, "stock": 90, "reorder_level": 20},
    {"name": "Gel Pen Pack (10 pcs)", "sku": "STAT-302", "category": "Stationery", "price": 149, "stock": 8, "reorder_level": 15},
    {"name": "Sticky Notes Cube", "sku": "STAT-303", "category": "Stationery", "price": 99, "stock": 54, "reorder_level": 10},
    {"name": "Whiteboard Markers (4-Color)", "sku": "STAT-304", "category": "Stationery", "price": 179, "stock": 2, "reorder_level": 10},
    # Furniture
    {"name": "Ergonomic Office Chair", "sku": "FURN-401", "category": "Furniture", "price": 8999, "stock": 9, "reorder_level": 4},
    {"name": "LED Desk Lamp", "sku": "FURN-402", "category": "Furniture", "price": 1199, "stock": 14, "reorder_level": 5},
    {"name": "Monitor Riser Shelf", "sku": "FURN-403", "category": "Furniture", "price": 1699, "stock": 3, "reorder_level": 5},
    # Grocery / Pantry
    {"name": "Arabica Coffee Beans (500g)", "sku": "GROC-501", "category": "Grocery", "price": 649, "stock": 30, "reorder_level": 8},
    {"name": "Green Tea Bags (50 Count)", "sku": "GROC-502", "category": "Grocery", "price": 299, "stock": 6, "reorder_level": 10},
    {"name": "Dark Chocolate Bar (70%)", "sku": "GROC-503", "category": "Grocery", "price": 180, "stock": 45, "reorder_level": 12},
    {"name": "Roasted Almonds (250g)", "sku": "GROC-504", "category": "Grocery", "price": 349, "stock": 4, "reorder_level": 8},
]


def seed_initial_data() -> None:
    """Insert sample products and orders if no products exist yet."""
    with Session(engine) as session:
        existing_product = session.exec(select(Product)).first()
        if existing_product is not None:
            return

        products = [Product(**item) for item in SAMPLE_PRODUCTS]
        session.add_all(products)
        session.flush()

        # Seed a few completed sample orders referencing the created products
        sample_orders = [
            ("Aarav Sharma", [(products[0], 2), (products[5], 3)]),
            ("Priya Verma", [(products[1], 1), (products[6], 1), (products[9], 2)]),
            ("Rohan Mehta", [(products[13], 1), (products[14], 1)]),
            ("Ananya Iyer", [(products[16], 2), (products[18], 4)]),
        ]

        for customer_name, items in sample_orders:
            order = Order(customer_name=customer_name, status="PLACED")
            session.add(order)
            session.flush()
            for product, quantity in items:
                session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=quantity,
                        price_at_purchase=product.price,
                    )
                )

        session.commit()
