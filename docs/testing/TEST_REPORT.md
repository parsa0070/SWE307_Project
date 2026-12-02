
# StockSense — Software Testing Report

## 1. Project Information

- Course: SWE307 — Software Systems Analysis and Design
- Project: StockSense Inventory Management System
- Project type: Single-shop inventory management system
- Responsible role: Backend Developer and Test Engineer
- Test execution date: 3 December 2026
- Testing scope: Backend services, repositories, database,
  JSON API endpoints and HTML page route infrastructure.

## 2. Testing Objectives

The testing process was designed to verify that StockSense:

1. Authenticates users correctly.
2. Enforces administrator and staff permissions.
3. Supports product and catalog management.
4. Records incoming and outgoing stock accurately.
5. Prevents inventory quantities from becoming negative.
6. Identifies low-stock products correctly.
7. Enforces valid purchase order status transitions.
8. Updates inventory when purchase orders are received.
9. Maintains transaction consistency during failures.
10. Generates accurate stock reports.
11. Handles invalid input and missing resources.
12. Protects authenticated HTML page routes.

## 3. Testing Environment

| Component | Version or Description |
|-----------|------------------------|
| Operating system | Windows 10 |
| Python | 3.12.3 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| coverage.py | 7.18.0 |
| Flask | 3.1.3 |
| Flask-SQLAlchemy | 3.1.1 |
| Flask-Login | 0.6.3 |
| Database | SQLite |
| Test database | In-memory SQLite |
| Development environment | Visual Studio Code |
| Version control | Git and GitHub |

The testing dependencies were verified using pip check.

Result:

    No broken requirements found.

## 4. Testing Methodology

### 4.1 Unit Testing

Unit tests verify individual business rules,
service operations, model behavior and validation
functions.

Examples include:

- Positive integer quantity validation.
- Monetary value validation.
- Low-stock threshold calculation.
- Stock delivery and sale operations.
- Purchase order status transitions.

### 4.2 Integration Testing

Integration tests verify communication between:

- Flask routes.
- Authentication and authorization components.
- Business services.
- Repositories.
- SQLAlchemy models.
- SQLite database transactions.

The Flask test client is used to simulate HTTP
requests and validate response status codes,
JSON structures and database changes.

### 4.3 Authorization Testing

Authorization tests verify access for:

- Unauthenticated users.
- Authenticated staff users.
- Authenticated administrator users.

Protected JSON API endpoints return HTTP 401
for unauthenticated requests.

Administrator-only operations return HTTP 403
when requested by staff users.

Protected HTML pages redirect unauthenticated
users to the login page.

### 4.4 Negative and Edge-Case Testing

Negative tests verify application behavior when
invalid operations are attempted.

Examples include:

- Incorrect login credentials.
- Missing request fields.
- Malformed JSON request bodies.
- Invalid product prices.
- Invalid stock quantities.
- Duplicate product SKUs.
- Missing database references.
- Insufficient inventory.
- Duplicate purchase order items.
- Invalid purchase order status transitions.
- Repeated order reception.
- Unauthorized access attempts.

### 4.5 Transaction Testing

Transaction tests verify that a failed operation
does not leave partially completed database changes.

Purchase order reception is performed within
one transaction.

If an item delivery fails, the transaction
is rolled back to preserve inventory consistency.

### 4.6 Regression Testing

The entire automated test suite was executed
after implementing new components.

Regression testing was used to detect whether
new changes affected previously working features.

### 4.7 Manual Browser Testing

A temporary HTML template was implemented for
local integration testing.

Manual browser testing verified:

- Login page rendering.
- Successful authentication.
- Dashboard redirection.
- Navigation between placeholder pages.
- Login and logout functionality.

The final frontend design is outside the scope
of this recorded testing baseline.

## 5. Functional Requirement Verification

| Requirement | Verification | Result |
|-------------|--------------|--------|
| User authentication | Valid and invalid login tests | PASS |
| Role-based authorization | Admin, staff and guest tests | PASS |
| Product management | Create, read, update and delete | PASS |
| Product search | Name and SKU search support | PASS |
| Category management | Retrieval, creation and validation | PASS |
| Supplier management | Retrieval, creation and validation | PASS |
| Incoming stock | Delivery recording | PASS |
| Outgoing stock | Sale recording | PASS |
| Negative stock prevention | Insufficient stock rejection | PASS |
| Low-stock detection | Quantity at or below threshold | PASS |
| Purchase order creation | Draft creation and item validation | PASS |
| Order status management | Valid and invalid transitions | PASS |
| Order reception | Inventory updates and status changes | PASS |
| Duplicate reception prevention | Repeated reception rejected | PASS |
| Transaction consistency | Simulated failure and rollback | PASS |
| Stock reporting | Inventory and movement totals | PASS |
| HTML page permissions | Guest, staff and admin access | PASS |

The PASS results refer to the implemented test
scenarios and do not imply exhaustive verification
of every possible input or execution condition.

## 6. Automated Test Suite

| Test File | Passed Tests |
|-----------|-------------:|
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
| Total | 190 |

## 7. Final Test Execution Results

- Tests collected: 190
- Tests passed: 190
- Tests failed: 0
- Test pass rate: 100%
- Execution time: 55.21 seconds

Verified terminal result:

    190 passed in 55.21s

All recorded automated tests passed successfully.

## 8. Code Coverage Analysis

Coverage was measured using pytest-cov
and coverage.py.

The measurement scope was the Python
application package named app.

### 8.1 Initial Coverage

| Metric | Result |
|--------|-------:|
| Automated tests | 134 |
| Total statements | 940 |
| Covered statements | 875 |
| Missing statements | 65 |
| Statement coverage | 93.09% |

### 8.2 Final Coverage

| Metric | Result |
|--------|-------:|
| Automated tests | 190 |
| Total statements | 940 |
| Covered statements | 932 |
| Missing statements | 8 |
| Excluded statements | 0 |
| Statement coverage | 99.15% |

The coverage tool displays the rounded result
as 99%.

Coverage calculation:

    Coverage = Covered Statements / Total Statements

    Coverage = 932 / 940 x 100

    Coverage = 99.15%

### 8.3 Coverage Improvement

- Additional automated tests: 56
- Additional covered statements: 57
- Coverage improvement: 6.06 percentage points
- Reduction in uncovered statements: 87.69%

The improvement was achieved by adding tests
without changing the existing application logic.

### 8.4 Component Coverage

| Component | Coverage |
|-----------|---------:|
| Application initialization | 100% |
| Repository layer | 100% |
| Transaction management | 100% |
| Authentication service | 100% |
| Product API | 100% |
| Category API | 100% |
| Supplier API | 100% |
| Stock API | 100% |
| Low-stock alert API | 100% |
| Purchase order API | 100% |
| Stock reporting API | 100% |
| Stock service | 100% |
| Reporting service | 100% |
| HTML UI routes | 100% |
| Product service | 99% |
| Order service | 98% |
| Purchase order model | 96% |
| Authentication API | 94% |
| Authentication helpers | 93% |

Individual file percentages are rounded
as displayed by coverage.py.

### 8.5 Remaining Uncovered Statements

| File | Missing | Line Numbers |
|------|--------:|--------------|
| app/auth.py | 2 | 16-17 |
| app/models/purchase_order.py | 1 | 69 |
| app/routes/auth_routes.py | 2 | 38, 43 |
| app/services/order_service.py | 2 | 165, 170 |
| app/services/product_service.py | 1 | 32 |
| Total | 8 | |

The remaining statements have not been excluded
from the coverage calculation.

## 9. Database Integrity Verification

SQLite database integrity was verified using
the following commands:

    PRAGMA integrity_check;
    PRAGMA foreign_keys;
    PRAGMA foreign_key_check;

Recorded results:

    Database integrity: ok
    Foreign key enforcement: 1
    Foreign key violations: []

All seven required database tables were present:

1. users
2. categories
3. suppliers
4. products
5. stock_movements
6. purchase_orders
7. purchase_order_items

The integrity checks did not detect structural
database problems or foreign key violations.

## 10. Demonstration Database Preservation

Automated tests use isolated in-memory databases.

The original demonstration database was checked
before and after automated testing.

| Record Type | Expected | Actual |
|-------------|---------:|-------:|
| Users | 2 | 2 |
| Products | 15 | 15 |
| Categories | 3 | 3 |
| Suppliers | 2 | 2 |
| Low-stock products | 6 | 6 |
| Stock movements | 0 | 0 |
| Purchase orders | 0 | 0 |

No unexpected changes were detected in the
verified demonstration record counts.

## 11. Representative Test Scenarios

### TC-01 — Successful Authentication

Input: Valid administrator credentials.

Expected result:

- HTTP 200.
- Authenticated administrator session.
- User identity and role returned.

Actual result: PASS.

### TC-02 — Invalid Authentication

Input: Incorrect password.

Expected result:

- HTTP 401.
- No authenticated session established.

Actual result: PASS.

### TC-03 — Unauthorized Administration

Input: Staff user attempts administrator-only
product creation.

Expected result:

- HTTP 403.
- Operation rejected.

Actual result: PASS.

### TC-04 — Insufficient Inventory

Input: Sale quantity greater than available stock.

Expected result:

- HTTP 400.
- Inventory quantity remains unchanged.
- No stock movement is created.

Actual result: PASS.

### TC-05 — Low-Stock Threshold

Input: Product quantity becomes equal to its
reorder level.

Expected result:

- Product is identified as low stock.

Actual result: PASS.

### TC-06 — Purchase Order Reception

Precondition: Purchase order status is Sent.

Operation: Receive the purchase order.

Expected result:

- Stock quantities increase.
- Incoming stock movements are recorded.
- Order status becomes Received.
- Reception timestamp is recorded.

Actual result: PASS.

### TC-07 — Duplicate Order Reception

Precondition: Purchase order has already been received.

Operation: Attempt reception again.

Expected result:

- Operation rejected.
- Inventory is not increased a second time.

Actual result: PASS.

### TC-08 — Transaction Rollback

Input: Simulated failure during delivery of a
purchase order item.

Expected result:

- Transaction is rolled back.
- Partial inventory updates are prevented.

Actual result: PASS.

### TC-09 — Invalid Price

Input: Negative, non-numeric, non-finite or
excessively precise monetary value.

Expected result:

- Validation rejects the input.

Actual result: PASS.

### TC-10 — Protected HTML Page

Input: Unauthenticated request to the dashboard.

Expected result:

- HTTP 302.
- Redirection to /ui/login.

Actual result: PASS.

### TC-11 — Duplicate Order Item

Input: Purchase order containing the same
product more than once.

Expected result:

- HTTP 400.
- Invalid order creation is rolled back.

Actual result: PASS.

### TC-12 — Stock Report Accuracy

Operation: Generate a report after stock
movements and purchase order reception.

Expected result:

- Report totals reflect current inventory
  and recorded transactions.

Actual result: PASS.

## 12. Reproducing the Test Results

From the project root, activate the virtual
environment:

    .venv\Scripts\activate.bat

Install project dependencies:

    python -m pip install -r requirements.txt

Install coverage testing dependencies:

    python -m pip install pytest-cov==7.1.0 coverage==7.18.0

Run automated tests:

    python -m pytest -v

Run tests with coverage:

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov -v

Open the HTML coverage report on Windows:

    start htmlcov\index.html

The recorded baseline is 190 passing tests
and approximately 99% statement coverage.

Future changes may affect these results.

## 13. Testing Artifacts

Generated local artifacts include:

- .coverage
- htmlcov/
- .pytest_cache/

These files are excluded from version control
using the existing .gitignore configuration.

The automated test source files and this
testing report are maintained in the Git
repository.

## 14. Known Limitations and Future Verification

The current testing results demonstrate the
behavior of the implemented backend and
temporary UI route infrastructure.

The following limitations remain:

1. Eight Python statements remain uncovered.
2. Statement coverage does not establish
   complete branch or path coverage.
3. Final frontend integration requires testing
   after the frontend developer completes
   the actual HTML and JavaScript implementation.
4. Concurrent stock updates and simultaneous
   purchase order reception require further testing.
5. Production security requires additional
   verification and hardening.
6. Performance and load testing have not
   been formally conducted.
7. Cross-browser compatibility has not
   been comprehensively verified.
8. Compatibility with the latest architecture
   diagrams requires separate review.
9. Coverage excludes frontend JavaScript,
   HTML templates, seed.py, config.py and
   other files outside the app package.

The 100% test pass rate and 99.15% statement
coverage do not guarantee that the application
is free of defects.

## 15. Conclusion

The StockSense backend and HTML route
infrastructure achieved the following
verified testing results:

- 190 successful automated tests.
- Zero failed automated tests.
- 100% automated test pass rate.
- 99.15% Python application statement coverage.
- 19 implemented JSON API endpoints.
- 10 implemented HTML page routes.
- Seven verified database tables.
- Zero detected foreign key violations.

The implemented functional scenarios passed
the recorded tests, including authentication,
authorization, inventory management,
low-stock alerts, purchase order reception,
transaction rollback and reporting.

The backend is ready for final frontend
integration and subsequent system-level testing.
