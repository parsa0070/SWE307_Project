
# StockSense - Software Testing Report

## 1. Project Information

- Course: SWE307 - Software Systems Analysis and Design
- University: Istinye University
- Group: 17
- Project: StockSense Inventory Management System
- Project type: Single-shop inventory management system
- Responsible student: Parsa Khaleghirad
- Responsible role: Backend Developer and Test Engineer
- Final recorded test execution date: 4 December 2026
- Verified testing commit: 337f744
- Development branch: frontend-integration

Testing scope includes backend services, repositories,
database models, JSON API endpoints, Flask HTML routes,
frontend integration and selected manual browser scenarios.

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
13. Prevents unsafe supplier and category deletion.
14. Integrates the frontend with the existing Flask API.
15. Supports responsive desktop and mobile layouts.
16. Preserves the original demonstration database.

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
| SQLAlchemy | 2.1.9 |
| Werkzeug | 3.1.9 |
| Database | SQLite |
| Automated test database | In-memory SQLite |
| Manual frontend test database | Separate persistent SQLite database |
| Template engine | Jinja2 |
| Frontend styling | Bootstrap 5 and custom CSS |
| Browser | Google Chrome |
| Mobile simulation | iPhone 12 Pro, 390 x 844 |
| Development environment | Visual Studio Code |
| Version control | Git and GitHub |

Dependency compatibility was verified using:

    python -m pip check

Recorded result:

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
- Maximum text length validation.
- Invalid session user identifiers.
- Purchase order status transitions.
- Invalid order cancellation and reception.

### 4.2 Integration Testing

Integration tests verify communication between:

- Flask routes.
- Authentication and authorization components.
- Business services.
- Repositories.
- SQLAlchemy models.
- SQLite database transactions.

The Flask test client is used to simulate HTTP
requests and verify response status codes, JSON
structures and database changes.

### 4.3 Authorization Testing

Authorization tests verify access for:

- Unauthenticated users.
- Authenticated staff users.
- Authenticated administrator users.

Protected JSON API endpoints return HTTP 401
for unauthenticated requests.

Administrator-only operations return HTTP 403
when requested by unauthorized staff users.

Protected HTML pages redirect unauthenticated
users to the login page.

Staff users cannot bypass administrator-only
page restrictions by entering protected URLs.

### 4.4 Negative and Edge-Case Testing

Negative testing includes:

- Incorrect login credentials.
- Missing request fields.
- Invalid password types.
- Empty login credentials.
- Malformed JSON request bodies.
- Invalid product prices.
- Invalid stock quantities.
- Duplicate product SKUs.
- Missing database references.
- Insufficient inventory.
- Duplicate purchase order items.
- Invalid purchase order status transitions.
- Repeated order reception.
- Missing receiving users.
- Purchase orders containing no items.
- Unauthorized access attempts.
- Unsafe supplier and category deletion.
- Simulated database integrity exceptions.

### 4.5 Transaction Testing

Transaction tests verify that failed operations
do not leave partially completed database changes.

Purchase order reception is performed within
one database transaction.

If an item delivery fails, the transaction
is rolled back to preserve inventory consistency.

### 4.6 Regression Testing

The complete automated test suite was executed
after implementing new components and integrating
the frontend.

Regression testing was used to detect whether
new changes affected previously working features.

The final recorded regression execution contained
217 passing tests and zero failures.

### 4.7 Manual Browser Testing

The integrated Jinja2, Bootstrap and JavaScript
frontend was tested using Google Chrome.

Manual scenarios included:

- Administrator and staff authentication.
- Dashboard rendering.
- Role-based navigation.
- Product viewing, searching and administration.
- Stock delivery and sale recording.
- Insufficient inventory rejection.
- Low-stock alert updates.
- Category and supplier creation and deletion.
- Purchase order creation.
- Purchase order status transitions.
- Purchase order reception.
- Purchase order cancellation.
- Stock report rendering.
- Direct restricted URL access.
- Logout.
- Responsive dashboard layout.
- Horizontal product table scrolling.

All ten Flask UI routes were manually visited
during frontend integration.

Mobile verification used browser simulation rather
than a physical mobile device.

### 4.8 Controlled Exception Simulation

Selected defensive scenarios use pytest monkeypatch
to simulate repository responses and exceptions.

These include:

- Category deletion integrity exceptions.
- Supplier deletion integrity exceptions.
- Missing users during purchase order reception.
- Purchase orders containing no items.
- Low-stock service delegation.

These tests verify error handling and service
behavior under controlled conditions.

They do not independently demonstrate real-world
concurrent database behavior.

## 5. Functional Requirement Verification

| Requirement | Verification | Result |
|-------------|--------------|--------|
| User authentication | Valid and invalid login tests | PASS |
| Role-based authorization | Admin, staff and guest tests | PASS |
| Product management | Create, read, update and delete | PASS |
| Product search | Name and SKU search | PASS |
| Category management | Retrieval, creation and safe deletion | PASS |
| Supplier management | Retrieval, creation and safe deletion | PASS |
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
| Frontend integration | Manual browser scenarios | PASS |
| Responsive dashboard | Chrome mobile simulation | PASS |
| Responsive product table | Horizontal scrolling | PASS |
| Database integrity | SQLite integrity checks | PASS |

These results apply to the implemented and recorded
test scenarios.

They do not establish exhaustive verification of
every requirement or execution condition.

Formal team acceptance against the approved
requirements remains a separate activity.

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
| test_catalog_deletion.py | 11 |
| test_final_edge_cases.py | 16 |
| Total | 217 |

The original advanced backend baseline contained
190 passing tests.

Eleven additional catalog deletion tests increased
the test count to 201.

Sixteen final edge-case tests increased the test
count to 217.

## 7. Final Test Execution Results

| Metric | Result |
|--------|-------:|
| Tests collected | 217 |
| Tests passed | 217 |
| Tests failed | 0 |
| Test setup errors | 0 |
| Test pass rate | 100% |
| Execution time | 65.26 seconds |

Verified terminal result:

    217 passed in 65.26s (0:01:05)

All recorded automated tests passed successfully.

The strict 100% Python statement coverage threshold
was also satisfied.

## 8. Code Coverage Analysis

Coverage was measured using pytest-cov
and coverage.py.

The measurement scope was the Python application
package named app.

### 8.1 Coverage Development History

| Development Stage | Tests | Statements | Covered | Missing | Coverage |
|-------------------|------:|-----------:|--------:|--------:|---------:|
| Initial backend testing | 134 | 940 | 875 | 65 | 93.09% |
| Advanced backend testing | 190 | 940 | 932 | 8 | 99.15% |
| Frontend integration | 201 | 1003 | 991 | 12 | 98.80% |
| Additional edge cases | 213 | 1003 | 1001 | 2 | 99.80% |
| Final regression | 217 | 1003 | 1003 | 0 | 100% |

The number of measured Python statements
increased during catalog management development.

The final 16 edge-case tests were added without
changing the existing application logic.

### 8.2 Final Coverage

| Metric | Result |
|--------|-------:|
| Automated tests | 217 |
| Measured Python modules | 33 |
| Total statements | 1003 |
| Covered statements | 1003 |
| Missing statements | 0 |
| Excluded statements | 0 |
| Statement coverage | 100% |

Coverage calculation:

    Coverage = Covered Statements / Total Statements

    Coverage = 1003 / 1003 x 100

    Coverage = 100%

### 8.3 Coverage Improvement

Compared with the initial 134-test baseline:

- Additional automated tests: 83
- Additional covered statements: 128
- Coverage improvement: 6.91 percentage points
- Remaining uncovered statements: 0

Compared with the 190-test advanced backend baseline:

- Additional automated tests: 27
- Additional covered statements: 71
- Coverage improvement: approximately 0.85 percentage points

Compared with the 201-test integrated baseline:

- Additional automated tests: 16
- Additional covered statements: 12
- Coverage improvement: approximately 1.20 percentage points

### 8.4 Component Coverage

| Component | Coverage |
|-----------|---------:|
| Application initialization | 100% |
| Authentication helpers | 100% |
| Shared extensions | 100% |
| Database models | 100% |
| Repository layer | 100% |
| Transaction management | 100% |
| Authentication API | 100% |
| Product API | 100% |
| Category API | 100% |
| Supplier API | 100% |
| Stock API | 100% |
| Low-stock alert API | 100% |
| Purchase order API | 100% |
| Stock reporting API | 100% |
| HTML UI routes | 100% |
| Authentication service | 100% |
| Product service | 100% |
| Order service | 100% |
| Stock service | 100% |
| Reporting service | 100% |
| Overall Python statement coverage | 100% |

### 8.5 Resolution of Previously Uncovered Statements

| File | Previously Missing | Final Missing |
|------|-------------------:|--------------:|
| app/auth.py | 2 | 0 |
| app/models/purchase_order.py | 1 | 0 |
| app/routes/auth_routes.py | 2 | 0 |
| app/routes/category_routes.py | 2 | 0 |
| app/routes/supplier_routes.py | 2 | 0 |
| app/services/order_service.py | 2 | 0 |
| app/services/product_service.py | 1 | 0 |
| Total | 12 | 0 |

No statements were excluded to achieve the
100% coverage result.

## 9. Database Integrity Verification

Both persistent SQLite databases were inspected
using read-only database connections.

Verification commands included:

    PRAGMA integrity_check;
    PRAGMA foreign_key_check;

Recorded results for both databases:

    Integrity: [('ok',)]
    Foreign key violations: []

The application enables SQLite foreign key
enforcement for its database connections.

All seven database tables were present:

1. users
2. categories
3. suppliers
4. products
5. stock_movements
6. purchase_orders
7. purchase_order_items

The integrity checks detected no structural
database problems or foreign key violations.

## 10. Demonstration Database Preservation

Automated tests use isolated in-memory databases.

Manual frontend tests use a separate persistent
SQLite database.

| Record Type | Original Database | Testing Database |
|-------------|------------------:|-----------------:|
| Users | 2 | 2 |
| Products | 15 | 15 |
| Categories | 3 | 3 |
| Suppliers | 2 | 2 |
| Stock movements | 0 | 6 |
| Purchase orders | 0 | 2 |
| Purchase order items | 0 | 3 |
| Total records | 22 | 33 |

Database paths:

    instance/stocksense.db

    instance/stocksense_frontend_test.db

The original database retained its initial
record counts.

The testing database retained the transactions
generated during frontend verification.

Both databases are excluded from Git.

The recorded checks demonstrate structural
integrity and transaction isolation.

They do not constitute byte-for-byte comparison
against a previously recorded database checksum.

## 11. Representative Test Scenarios

### TC-01 - Successful Authentication

Input: Valid administrator credentials.

Expected result:

- HTTP 200.
- Authenticated administrator session.
- User identity and role returned.

Actual result: PASS.

### TC-02 - Invalid Authentication

Input: Incorrect password.

Expected result:

- HTTP 401.
- No authenticated session established.

Actual result: PASS.

### TC-03 - Unauthorized Administration

Input: Staff user attempts administrator-only
product creation.

Expected result:

- HTTP 403.
- Operation rejected.

Actual result: PASS.

### TC-04 - Insufficient Inventory

Input: Sale quantity greater than available stock.

Expected result:

- HTTP 400.
- Inventory quantity remains unchanged.
- No stock movement is created.

Actual result: PASS.

### TC-05 - Low-Stock Threshold

Input: Product quantity equals its reorder level.

Expected result:

- Product is identified as low stock.

Actual result: PASS.

### TC-06 - Purchase Order Reception

Precondition: Purchase order status is Sent.

Expected result:

- Stock quantities increase.
- Incoming stock movements are recorded.
- Order status becomes Received.
- Reception timestamp is recorded.

Actual result: PASS.

### TC-07 - Duplicate Order Reception

Precondition: Purchase order is already Received.

Expected result:

- Operation rejected.
- Inventory is not increased a second time.

Actual result: PASS.

### TC-08 - Transaction Rollback

Input: Simulated failure during delivery of a
purchase order item.

Expected result:

- Transaction is rolled back.
- Partial inventory updates are prevented.

Actual result: PASS.

### TC-09 - Invalid Price

Input: Negative, non-numeric, non-finite or
excessively precise monetary value.

Expected result:

- Invalid input is rejected.

Actual result: PASS.

### TC-10 - Protected HTML Page

Input: Unauthenticated request to the dashboard.

Expected result:

- HTTP 302.
- Redirection to the login page.

Actual result: PASS.

### TC-11 - Duplicate Order Item

Input: Purchase order containing the same
product more than once.

Expected result:

- HTTP 400.
- Invalid order creation is rolled back.

Actual result: PASS.

### TC-12 - Stock Report Accuracy

Operation: Generate a report after stock movements
and purchase order reception.

Expected result:

- Report totals reflect current inventory
  and recorded transactions.

Actual result: PASS.

### TC-13 - Safe Category Deletion

Input: Administrator attempts to delete a category
containing existing products.

Expected result:

- HTTP 400.
- Category and dependent products are preserved.

Actual result: PASS.

### TC-14 - Safe Supplier Deletion

Input: Administrator attempts to delete a supplier
with associated products or purchase order history.

Expected result:

- HTTP 400.
- Supplier and dependent records are preserved.

Actual result: PASS.

### TC-15 - Invalid Purchase Order Reception

Input: Receive an order with Draft, Received
or Cancelled status.

Expected result:

- Invalid transition rejected.
- Existing order status remains unchanged.

Actual result: PASS.

### TC-16 - Database Integrity Exception Handling

Input: Simulated IntegrityError during supplier
or category deletion.

Expected result:

- HTTP 400.
- Appropriate dependency error returned.

Actual result: PASS.

Testing method: Controlled exception simulation.

### TC-17 - Responsive Dashboard

Environment: Chrome mobile simulation,
iPhone 12 Pro, 390 x 844.

Expected result:

- Statistics displayed in two columns.
- Navigation remains accessible.
- Logout button remains visible.

Actual result: PASS.

### TC-18 - Responsive Product Table

Environment: Chrome mobile simulation.

Expected result:

- Product table scrolls horizontally.
- Edit and Delete buttons remain accessible.

Actual result: PASS.

### TC-19 - Staff Reporting Restriction

Input: Authenticated staff user manually opens
the administrator-only report page.

Expected result:

- Permission Denied page.
- No confidential reporting data displayed.

Actual result: PASS.

HTTP authorization status is also verified
by the automated UI test suite.

### TC-20 - Database Isolation

Operation: Compare original and frontend
testing database integrity and record counts.

Expected result:

- Both databases pass integrity checks.
- No foreign key violations.
- Manual transactions remain in the testing database.

Actual result: PASS.

## 12. Reproducing the Test Results

From the project root, activate the virtual
environment:

    .venv\Scripts\activate.bat

Install project dependencies:

    python -m pip install -r requirements.txt

Install testing dependencies:

    python -m pip install -r requirements-dev.txt

Run all automated tests:

    python -m pytest -v

Run strict coverage verification:

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov --cov-fail-under=100 -q

Expected recorded baseline:

    TOTAL    1003    0    100%

    Required test coverage of 100% reached.
    Total coverage: 100.00%

    217 passed

Open the generated HTML coverage report:

    start htmlcov\index.html

Execution time may vary depending on the system.

Future application changes may affect the
test count and coverage results.

## 13. Testing Artifacts

Generated local testing artifacts include:

- .coverage
- htmlcov/
- .pytest_cache/

These generated files are excluded from Git.

Automated test source files and testing
documentation are maintained in the repository.

The final coverage report and terminal results
provide supporting evidence for report Section 5.12.

### 13.1 Recorded Manual Frontend Testing Results

| Metric | Result |
|--------|-------:|
| Products | 15 |
| Total inventory units | 234 |
| Low-stock products | 5 |
| Out-of-stock products | 1 |
| Inventory value | 9055.00 |
| Stock movements | 6 |
| Incoming stock units | 60 |
| Outgoing stock units | 45 |
| Purchase orders | 2 |
| Draft orders | 0 |
| Sent orders | 0 |
| Received orders | 1 |
| Cancelled orders | 1 |

These values describe the recorded frontend
testing database, not the initial demonstration
database.

### 13.2 Purchase Order Verification

Purchase Order 1:

- Initial status: Draft
- Intermediate status: Sent
- Final status: Received
- Water ordered: 10 units
- Coffee ordered: 5 units
- Total purchase cost: 530.00

Verified inventory changes:

- Water: 50 to 60 units
- Coffee: 3 to 8 units
- Total inventory: 219 to 234 units
- Low-stock products: 6 to 5

Purchase Order 2:

- Initial status: Draft
- Final status: Cancelled
- Orange Juice ordered: 10 units
- Total purchase cost: 250.00
- Orange Juice inventory remained unchanged.

### 13.3 Version Control Evidence

| Testing Milestone | Commit |
|-------------------|--------|
| Advanced backend testing | b5f6b1c |
| Isolated frontend testing environment | 0f4a359 |
| Catalog deletion testing | a3cbd32 |
| Purchase order integration | 79f0809 |
| Stock reporting integration | b2c567d |
| Responsive Jinja2 integration | ec9e2ea |
| Final 100% statement coverage | 337f744 |

## 14. Known Limitations and Future Verification

The following limitations remain:

1. Statement coverage does not establish complete
   branch or execution path coverage.
2. Frontend JavaScript coverage has not been measured.
3. Physical mobile device testing has not been performed.
4. Comprehensive cross-browser testing remains pending.
5. Concurrent stock updates require further testing.
6. Simultaneous purchase order reception requires
   further testing.
7. Production security requires additional hardening.
8. Performance and load testing have not been
   formally conducted.
9. Some defensive scenarios use controlled
   exceptions and mocked repository responses.
10. Compatibility with final approved architecture
    diagrams requires separate review.
11. Formal team acceptance testing remains pending.
12. External supplier communication is not implemented.

Coverage excludes frontend JavaScript, HTML templates,
seed.py, config.py and other files outside the
measured app package.

The 100% automated test pass rate and 100% Python
statement coverage do not guarantee that the
application is free of defects.

## 15. Conclusion

The StockSense backend and integrated frontend
achieved the following verified results:

- 217 successful automated tests.
- Zero failed automated tests.
- 100% automated test pass rate.
- 100% Python application statement coverage.
- 1003 covered Python statements.
- Zero missing statements.
- Zero excluded statements.
- 33 fully covered Python modules.
- 21 implemented domain JSON API endpoints.
- Ten integrated Flask HTML page routes.
- Seven verified database tables.
- Two authenticated user roles.
- Zero detected foreign key violations.
- Verified database isolation.
- Successful manual desktop and simulated
  mobile frontend scenarios.

The implemented scenarios passed the recorded
tests, including authentication, authorization,
inventory management, catalog management,
low-stock alerts, purchase order reception,
transaction rollback and reporting.

The integrated implementation is available on
the frontend-integration branch.

The application is prepared for final team
acceptance review and submission preparation.

## 16. Academic and AI Usage Transparency

AI assistance was used for test development,
debugging, frontend adaptation, coverage analysis
and documentation preparation.

All reported automated testing results were
obtained through local execution.

The responsible student reviewed and executed
the test suite and examined its results.

AI-assisted contributions are documented in:

[AI Usage Log](../ai-usage/AI_USAGE_LOG.md)
