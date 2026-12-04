
# StockSense Application

Application code (Parsa Khaleghirad, Umut)

## Responsibilities

### Parsa Khaleghirad

- Backend development.
- Database implementation.
- Business services and repositories.
- Authentication and authorization.
- API development.
- Frontend adaptation and Flask integration.
- Automated software testing.
- Regression and coverage verification.
- Technical documentation.

### Umut

- Original frontend design.
- User interface and user experience contributions.

The original frontend design was adapted to communicate
with the existing Flask backend.

## Application Layers

### models/

Contains the seven relational database models:

- User
- Category
- Supplier
- Product
- StockMovement
- PurchaseOrder
- PurchaseOrderItem

Models define database entities, relationships,
constraints and domain-specific behavior.

### repositories/

Contains data access and transaction management:

- UserRepository
- CatalogRepository
- ProductRepository
- StockMovementRepository
- OrderRepository
- Transaction

Repositories separate database operations from
application business logic.

Transaction management coordinates database commits
and rollbacks.

### services/

Contains application business logic:

- AuthService
- ProductService
- StockService
- OrderService
- ReportService

Services coordinate validation, business rules,
repositories and database transactions.

Purchase order reception is performed atomically.

### routes/

Contains the JSON API route modules:

- auth_routes.py
- product_routes.py
- category_routes.py
- supplier_routes.py
- stock_routes.py
- alert_routes.py
- order_routes.py
- report_routes.py

The application implements 21 domain JSON API
endpoints.

The ui.py module provides ten Flask HTML page routes.

All protected operations enforce server-side
authentication and authorization.

### templates/

Contains Jinja2 HTML templates.

The ui_placeholder.html file now provides the
integrated StockSense frontend, including:

- Authentication interface.
- Role-based navigation.
- Dashboard.
- Product management.
- Stock operations.
- Low-stock alerts.
- Supplier and category management.
- Purchase order management.
- Stock reporting.
- Permission-denied pages.

The original template filename was retained for
compatibility with existing Flask routes.

### static/

Contains frontend application resources.

    static/stocksense/app.js
    static/stocksense/style.css

The JavaScript implementation communicates with
the Flask JSON API using same-origin Fetch requests.

The interface uses Bootstrap 5 and custom CSS
for responsive desktop and mobile layouts.

### auth.py

Provides Flask-Login initialization, session user
loading and role-based API authorization.

### extensions.py

Defines the shared SQLAlchemy and Flask-Login
extension instances.

### __init__.py

Contains the application factory, database
initialization and blueprint registration.

SQLite foreign key enforcement is enabled by
the application.

## Backend Development Milestones

| Milestone | Commit |
|-----------|--------|
| Flask skeleton and database models | c1ed1ee |
| Demonstration data | dd3a650 |
| Repositories and transactions | d6dd098 |
| Business services | eadc1e2 |
| Authentication and authorization | 762c449 |
| Complete initial JSON API | 81e92e5 |
| HTML routes and UI tests | 7e458c9 |
| Advanced testing and testing report | b5f6b1c |

## Frontend Integration Milestones

| Milestone | Commit |
|-----------|--------|
| Frontend design and authentication | b3191a1 |
| Dashboard and low-stock alerts | d108f44 |
| Product management and isolated testing | 0f4a359 |
| Stock in/out operations | c2888d6 |
| Supplier and category management | a3cbd32 |
| Purchase order management | 79f0809 |
| Stock reporting and administrator permissions | b2c567d |
| Jinja2 and responsive Bootstrap integration | ec9e2ea |
| Final edge-case testing and 100% coverage | 337f744 |

These milestones were implemented with AI-assisted
development guidance, local execution, debugging,
testing and Git version control.

## Verified Application Baseline

Date: 4 December 2026.

| Metric | Result |
|--------|-------:|
| Database tables | 7 |
| Domain JSON API endpoints | 21 |
| HTML page routes | 10 |
| Authenticated user roles | 2 |
| Automated tests | 217 |
| Passed tests | 217 |
| Failed tests | 0 |
| Test pass rate | 100% |
| Python statement coverage | 100% |
| Measured Python modules | 33 |
| Covered statements | 1003/1003 |
| Missing statements | 0 |
| Excluded statements | 0 |
| Detected foreign key violations | 0 |

Verified testing commit: `337f744`.

Development branch: `frontend-integration`.

## Application Execution

From the project root, activate the virtual
environment:

    .venv\Scripts\activate.bat

Start the application:

    python run.py

Application login:

    http://127.0.0.1:5000/ui/login

## Isolated Frontend Testing

The separate frontend testing runner is:

    python run_frontend_test.py

Testing login:

    http://127.0.0.1:5001/ui/login

Persistent database separation:

| Environment | Database |
|-------------|----------|
| Demonstration | instance/stocksense.db |
| Frontend testing | instance/stocksense_frontend_test.db |
| Automated testing | In-memory SQLite |

Both persistent databases passed integrity checks
with zero detected foreign key violations.

Both databases are excluded from Git.

The original demonstration database retained
its initial record counts during frontend testing.

## Automated Testing

Run the complete regression suite from the project
root:

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov --cov-fail-under=100 -q

Recorded result:

    217 passed in 65.26s

    TOTAL    1003    0    100%

The strict 100% coverage threshold was satisfied.

Open the HTML coverage report on Windows:

    start htmlcov\index.html

## Access Control

Administrator permissions include:

- Product creation, modification and deletion.
- Category and supplier creation and safe deletion.
- Stock operations.
- Purchase order management.
- Stock reporting.

Staff permissions include:

- Dashboard access.
- Product viewing and searching.
- Read-only category and supplier access.
- Incoming and outgoing stock operations.
- Low-stock alerts.

Protected JSON APIs reject unauthenticated users
with HTTP 401.

Administrator-only operations reject unauthorized
staff users with HTTP 403.

Protected HTML pages redirect unauthenticated
visitors to the login page.

## Integration Documentation

- [Main Project README](../README.md)
- [API Documentation](../docs/api_examples.md)
- [Software Testing Report](../docs/testing/TEST_REPORT.md)
- [Testing Documentation](../docs/testing/README.md)
- [UI Documentation](../docs/ui/README.md)
- [AI Usage Log](../docs/ai-usage/AI_USAGE_LOG.md)

## Remaining Verification and Limitations

The frontend has been integrated with the existing
Flask JSON API endpoints and HTML page routes.

The recorded automated regression suite passed
successfully after integration.

Remaining verification activities include:

- Formal team acceptance testing.
- Comprehensive cross-browser testing.
- Physical mobile device testing.
- JavaScript automated coverage.
- Complete branch and path coverage.
- Concurrent stock transaction testing.
- Concurrent purchase order reception testing.
- Performance and load testing.
- Production security hardening.
- Review against final approved architecture.
- Team approval before merging into main.

Some defensive test scenarios use simulated
exceptions and mocked repository responses.

The verified 100% Python statement coverage does
not establish complete software correctness.

StockSense is intended for academic development
and local demonstration.
