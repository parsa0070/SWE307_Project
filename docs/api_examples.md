
# StockSense API Documentation

## 1. Project Information

Course: SWE307 - Software Systems Analysis and Design

Project: StockSense Inventory Management System

Backend: Python, Flask, Flask-SQLAlchemy, SQLite
Authentication: Flask-Login
Frontend: HTML, CSS, Bootstrap and JavaScript
Testing: pytest

## 2. Running the Backend

Activate the virtual environment:

    .venv\Scripts\activate.bat

Install dependencies if required:

    python -m pip install -r requirements.txt

Initialize demonstration data:

    python seed.py

Start the application:

    python run.py

Base URL:

    http://127.0.0.1:5000

Health check:

    GET /health

Expected response:

    {"status": "ok"}

## 3. Demonstration Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@stocksense.test | Admin123! |
| Staff | staff@stocksense.test | Staff123! |

These accounts are intended for local demonstration
and development only.

## 4. Authentication and Authorization

The API uses cookie-based session authentication.

The frontend must authenticate the user through
POST /login before accessing protected endpoints.

The browser must preserve the session cookie.

For same-origin JavaScript requests:

    credentials: "same-origin"

Recommended request header for JSON bodies:

    Content-Type: application/json

Do not submit the user's role or user ID as proof
of authorization. The backend determines the
authenticated identity from the session.

## 5. API Endpoint Summary

| Method | Endpoint | Allowed Roles |
|--------|----------|---------------|
| POST | /login | Public |
| POST | /logout | Admin, Staff |
| GET | /me | Admin, Staff |
| GET | /products | Admin, Staff |
| POST | /products | Admin |
| PUT | /products/{id} | Admin |
| DELETE | /products/{id} | Admin |
| GET | /categories | Admin, Staff |
| POST | /categories | Admin |
| DELETE | /categories/{id} | Admin |
| GET | /suppliers | Admin, Staff |
| POST | /suppliers | Admin |
| DELETE | /suppliers/{id} | Admin |
| POST | /stock/in | Admin, Staff |
| POST | /stock/out | Admin, Staff |
| GET | /alerts/low-stock | Admin, Staff |
| GET | /orders | Admin |
| POST | /orders | Admin |
| PUT | /orders/{id}/status | Admin |
| POST | /orders/{id}/receive | Admin |
| GET | /reports/stock | Admin |

Total: 21 domain JSON API endpoints.

## 6. Authentication Endpoints

### 6.1 POST /login

Request:

```json
{
    "email": "admin@stocksense.test",
    "password": "Admin123!"
}
```

Successful response: HTTP 200

```json
{
    "message": "Login successful.",
    "user": {
        "id": 1,
        "name": "Shop Owner",
        "role": "admin"
    }
}
```

Invalid credentials return HTTP 401.

Missing or invalid request fields return HTTP 400.

### 6.2 GET /me

Returns the currently authenticated user.

Successful response: HTTP 200

```json
{
    "id": 1,
    "name": "Shop Owner",
    "role": "admin"
}
```

### 6.3 POST /logout

No request body required.

Successful response: HTTP 200

```json
{
    "message": "Logout successful."
}
```

Protected endpoints return HTTP 401 after logout.

## 7. Product Management

### 7.1 GET /products

Returns an array of products.

Optional search parameter:

    GET /products?search=water

Search supports product names and SKUs.

Example product object:

```json
{
    "id": 1,
    "name": "Water",
    "sku": "P001",
    "category_id": 1,
    "supplier_id": 2,
    "unit_price": 10.0,
    "quantity": 50,
    "reorder_level": 10,
    "low_stock": false
}
```

Successful response: HTTP 200.

### 7.2 POST /products

Administrator only.

Request:

```json
{
    "name": "Apple Juice",
    "sku": "NEW001",
    "category_id": 1,
    "supplier_id": 2,
    "unit_price": 35.0,
    "quantity": 20,
    "reorder_level": 5
}
```

Successful response: HTTP 201.

Returns the created product object.

SKU values must be unique.

Category and supplier IDs must exist.

Quantity, reorder level and unit price must
not be negative.

### 7.3 PUT /products/{id}

Administrator only.

Example:

    PUT /products/1

Request:

```json
{
    "name": "Mineral Water",
    "unit_price": 12.0,
    "reorder_level": 15
}
```

Successful response: HTTP 200.

Returns the updated product.

Direct quantity updates are not allowed.
Use the stock movement endpoints instead.

### 7.4 DELETE /products/{id}

Administrator only.

Successful response: HTTP 200.

```json
{
    "message": "Product deleted successfully."
}
```

Products associated with stock movements or
purchase order history cannot be deleted.

## 8. Category Management

### 8.1 GET /categories

Successful response: HTTP 200.

Example:

```json
[
    {
        "id": 1,
        "name": "Beverages"
    },
    {
        "id": 2,
        "name": "Snacks"
    },
    {
        "id": 3,
        "name": "Dairy"
    }
]
```

### 8.2 POST /categories

Administrator only.

Request:

```json
{
    "name": "Bakery"
}
```

Successful response: HTTP 201.

Returns the created category object.

Empty and duplicate category names are rejected.

## 9. Supplier Management

### 9.1 GET /suppliers

Successful response: HTTP 200.

Returns an array of supplier objects.

Supplier object format:

```json
{
    "id": 1,
    "name": "Example Supplier",
    "email": "supplier@example.com",
    "phone": null
}
```

### 9.2 POST /suppliers

Administrator only.

Request:

```json
{
    "name": "Bakery Supplier",
    "email": "bakery@example.com",
    "phone": "5550100"
}
```

Successful response: HTTP 201.

Name is required.

Email and phone are optional and may be null.

## 10. Stock Management

Both administrators and staff can perform stock
operations.

### 10.1 POST /stock/in

Records a delivery.

Request:

```json
{
    "product_id": 1,
    "quantity": 5
}
```

If the previous quantity was 10 and the reorder
level was 5, the response is:

```json
{
    "new_quantity": 15,
    "low_stock": false
}
```

Successful response: HTTP 200.

### 10.2 POST /stock/out

Records a sale.

Request:

```json
{
    "product_id": 1,
    "quantity": 2
}
```

If the previous quantity was 10 and the reorder
level was 5, the response is:

```json
{
    "new_quantity": 8,
    "low_stock": false
}
```

Successful response: HTTP 200.

Insufficient inventory returns HTTP 400.

Quantities must be positive integers.

Each successful operation creates a stock movement.

The authenticated user's ID is recorded automatically.

## 11. Low-Stock Alerts

### 11.1 GET /alerts/low-stock

Allowed roles: Admin and Staff.

Returns an array of product objects.

Business rule:

    quantity <= reorder_level

A product whose quantity equals its reorder level
is also considered low stock.

The endpoint returns an empty array if there
are no low-stock products.

Successful response: HTTP 200.

## 12. Purchase Order Management

All purchase order endpoints are administrator-only.

### 12.1 GET /orders

Returns an array of purchase orders.

Each order contains its items, status, timestamps
and total purchase cost.

Successful response: HTTP 200.

### 12.2 POST /orders

Creates a Draft purchase order.

Request:

```json
{
    "supplier_id": 2,
    "items": [
        {
            "product_id": 1,
            "quantity": 5,
            "unit_cost": 8.0
        }
    ]
}
```

Example successful response: HTTP 201.

```json
{
    "id": 1,
    "supplier_id": 2,
    "created_by": 1,
    "status": "Draft",
    "created_at": "2026-12-03T00:00:00",
    "received_at": null,
    "items": [
        {
            "id": 1,
            "product_id": 1,
            "quantity": 5,
            "unit_cost": 8.0,
            "subtotal": 40.0
        }
    ],
    "total": 40.0
}
```

IDs and timestamps are illustrative.

Products must belong to the selected supplier.

Orders must contain at least one item.

Creating an order does not increase stock.

### 12.3 PUT /orders/{id}/status

Send an order:

```json
{
    "status": "Sent"
}
```

Cancel an order:

```json
{
    "status": "Cancelled"
}
```

Successful response: HTTP 200.

Allowed transitions:

    Draft -> Sent
    Draft -> Cancelled
    Sent -> Cancelled

Invalid transitions return HTTP 400.

Marking an order as Sent updates its application
status only. The operation does not automatically
send an email or communicate with an external
supplier.

### 12.4 POST /orders/{id}/receive

No request body required.

Only Sent orders can be received.

Successful response: HTTP 200.

Returns the updated order with status Received.

Receiving an order:

- Increases stock for every order item.
- Creates an IN stock movement for every item.
- Records the receiving user's identity.
- Sets the order's received_at timestamp.
- Changes the status to Received.

These changes occur within one transaction.

Receiving the same order twice is rejected.

## 13. Stock Reporting

### 13.1 GET /reports/stock

Administrator only.

Successful response: HTTP 200.

Report fields:

| Field | Description |
|-------|-------------|
| total_products | Number of product records |
| total_units | Sum of current quantities |
| inventory_value | Quantity multiplied by stored unit price |
| low_stock_count | Number of low-stock products |
| out_of_stock_count | Number of products with zero quantity |
| total_movements | Number of stock movement records |
| total_stock_in | Total recorded incoming units |
| total_stock_out | Total recorded outgoing units |
| total_orders | Number of purchase orders |
| order_summary | Order counts grouped by status |
| products | Array of all product objects |
| low_stock_products | Array of low-stock products |
| movements | Array of stock movement objects |
| orders | Array of purchase order objects |

Verified initial demonstration report values:

    total_products: 15
    total_units: 219
    inventory_value: 8355.0
    low_stock_count: 6
    out_of_stock_count: 1
    total_movements: 0
    total_stock_in: 0
    total_stock_out: 0
    total_orders: 0

Order summary format:

```json
{
    "Draft": 0,
    "Sent": 0,
    "Received": 0,
    "Cancelled": 0
}
```

Stock movement object format:

```json
{
    "id": 1,
    "product_id": 1,
    "user_id": 2,
    "type": "OUT",
    "quantity": 2,
    "created_at": "2026-12-03T00:00:00"
}
```

The movement object is illustrative.

Inventory value is based on stored product unit
prices and is not a realized revenue calculation.

## 14. HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Successful operation |
| 201 | Resource created |
| 400 | Invalid input or business rule violation |
| 401 | Authentication required or invalid credentials |
| 403 | Permission denied |
| 404 | Resource not found |

Example error response:

```json
{
    "error": "Permission denied."
}
```

The frontend should check the HTTP status before
processing a successful response.

## 15. JavaScript Integration Examples

### Login

```javascript
async function login(email, password) {
    const response = await fetch("/login", {
        method: "POST",
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            email: email,
            password: password
        })
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Login failed.");
    }

    return data.user;
}
```

### Retrieve Products

```javascript
async function getProducts(search = "") {
    const response = await fetch(
        "/products?search=" + encodeURIComponent(search),
        {
            credentials: "same-origin"
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed.");
    }

    return data;
}
```

### Record a Sale

```javascript
async function recordSale(productId, quantity) {
    const response = await fetch("/stock/out", {
        method: "POST",
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: quantity
        })
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Sale failed.");
    }

    return data;
}
```

## 16. Windows Command Prompt Examples

Start the Flask application in another terminal.

Login and save the session cookie:

    curl -c "%TEMP%\stocksense-cookies.txt" -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d "{\"email\":\"admin@stocksense.test\",\"password\":\"Admin123!\"}"

Get the authenticated user:

    curl -b "%TEMP%\stocksense-cookies.txt" http://127.0.0.1:5000/me

Get products:

    curl -b "%TEMP%\stocksense-cookies.txt" http://127.0.0.1:5000/products

Get low-stock alerts:

    curl -b "%TEMP%\stocksense-cookies.txt" http://127.0.0.1:5000/alerts/low-stock

Get stock report:

    curl -b "%TEMP%\stocksense-cookies.txt" http://127.0.0.1:5000/reports/stock

Logout:

    curl -b "%TEMP%\stocksense-cookies.txt" -c "%TEMP%\stocksense-cookies.txt" -X POST http://127.0.0.1:5000/logout

Remove the temporary cookie file:

    del "%TEMP%\stocksense-cookies.txt"


## 17. Automated Testing

Run the complete automated test suite:

    python -m pytest -v

Run regression tests with strict statement coverage:

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov --cov-fail-under=100 -q

### Verified Test Results

| Test File | Passed |
|-----------|-------:|
| test_auth.py | 17 |
| test_stock_service.py | 6 |
| test_order_service.py | 8 |
| test_stock_api.py | 11 |
| test_alert_api.py | 5 |
| test_order_api.py | 19 |
| test_report_api.py | 8 |
| test_api_integration.py | 25 |
| test_ui.py | 35 |
| test_edge_cases.py | 56 |
| test_catalog_deletion.py | 11 |
| test_final_edge_cases.py | 16 |
| Total | 217 |

### Final Testing Baseline

| Metric | Result |
|--------|-------:|
| Automated tests | 217 |
| Passed tests | 217 |
| Failed tests | 0 |
| Test pass rate | 100% |
| Python statement coverage | 100% |
| Covered statements | 1003/1003 |
| Missing statements | 0 |
| Excluded statements | 0 |
| Measured Python modules | 33 |
| Execution time | 65.26 seconds |

Verified execution date: 4 December 2026.

Verified testing commit: 337f744.

Recorded execution:

    217 passed in 65.26s

    Required test coverage of 100% reached.
    Total coverage: 100.00%

Automated tests use isolated in-memory SQLite
databases.

Manual frontend testing uses a separate persistent
SQLite database through run_frontend_test.py.

The original demonstration database retained its
initial record counts.

The recorded tests cover authentication,
authorization, product management, catalog
management, stock operations, low-stock alerts,
purchase order reception, reporting, transaction
rollback, HTML route permissions and defensive
error handling.

The coverage measurement applies to Python
statements within the app package. It does not
measure JavaScript, HTML templates, complete
branch coverage or production readiness.

See the detailed testing report:

[Software Testing Report](testing/TEST_REPORT.md)



## 18. Frontend Integration Notes

- Use the existing API routes and HTTP methods.
- Preserve the authenticated session cookie.
- Use /me to identify the logged-in user.
- Display administrator-only features conditionally.
- Backend permissions remain authoritative.
- Refresh products after stock transactions.
- Refresh low-stock alerts after stock transactions.
- Refresh orders and inventory after order reception.
- Display API error messages appropriately.
- Retrieve actual IDs rather than hardcoding them.
- Avoid modifying demonstration inventory during
  read-only verification.

The response structures in this document describe
the implemented API and should be coordinated with
the frontend developer.

## 19. Current Limitations

This implementation is intended for local academic
development and demonstration.

Production deployment requires additional security
hardening, persistent secret management, CSRF
protection and deployment configuration.

Concurrent stock updates and simultaneous order
reception have not been fully verified.

The verified 100% Python statement coverage and
100% automated test pass rate do not establish
complete branch coverage, JavaScript coverage,
software correctness or production readiness.
## Delete Supplier

DELETE /suppliers/{supplier_id}

Required role: Administrator

Deletes an unused supplier.

Deletion is prohibited if the supplier is associated
with existing products or purchase order history.

Response codes:

- 200: Supplier deleted successfully.
- 400: Supplier has existing dependencies.
- 401: Authentication required.
- 403: Administrator permission required.
- 404: Supplier not found.

## Delete Category

DELETE /categories/{category_id}

Required role: Administrator

Deletes an unused product category.

Deletion is prohibited if the category contains
existing products.

Response codes:

- 200: Category deleted successfully.
- 400: Category has existing dependencies.
- 401: Authentication required.
- 403: Administrator permission required.
- 404: Category not found.
