# Shop Inventory & Sales Manager API

A RESTful backend built with **FastAPI**, **SQLModel**, and **SQLite** for managing store products, tracking low-stock inventory, and placing multi-item customer orders with atomic stock deduction.

## Tech Stack

- **FastAPI** — API framework & automatic interactive OpenAPI/Swagger documentation
- **SQLModel** — ORM and Pydantic data validation
- **SQLite** — Local database (configurable via `DATABASE_URL`)
- **Uvicorn** — ASGI server
- **uv** — Python package & environment manager

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Health check |
| `GET` | `/products/` | List products (supports `?product_id=` and `?category=`) |
| `GET` | `/products/low-stock` | List products where `stock <= reorder_level` |
| `GET` | `/products/{product_id}` | Get a single product by ID |
| `POST` | `/products/create` | Create a new product (enforces unique `sku`) |
| `PUT` | `/products/update/{product_id}` | Update product details |
| `DELETE` | `/products/delete/{product_id}` | Delete a product by ID |
| `POST` | `/products/orders` | Place a multi-item order and deduct stock atomically |

## Run Locally

```bash
uv sync
uv run uvicorn main:app --reload
```

Open the interactive Swagger docs at `http://127.0.0.1:8000/docs`.

## Deploy on Render

This repository includes a `render.yaml` Blueprint for Render:

1. Push this repository to GitHub.
2. On [Render](https://render.com), choose **New + → Blueprint** (or **Web Service**) and connect your GitHub repository.
3. If creating a Web Service manually, use:
   - **Build Command:** `uv sync --frozen --no-dev`
   - **Start Command:** `uv run uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Once live, open `https://<your-service>.onrender.com/docs` to test and share the API.

> **Note:** On Render's free plan, the service sleeps after inactivity and ephemeral local `shop.db` data resets on restarts/redeploys. Set `DATABASE_URL` to a managed PostgreSQL URL for persistent storage.
