
# StockSense Application

Application code (Parsa Khaleghirad, Umut)

## Responsibilities

Parsa Khaleghirad:
Backend development and software testing.

Umut:
Frontend development and user interface integration.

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

### repositories/

Contains data access and transaction management:

- UserRepository
- CatalogRepository
- ProductRepository
- StockMovementRepository
- OrderRepository
- Transaction

### services/

Contains application business logic:

- AuthService
- ProductService
- StockService
- OrderService
- ReportService

Services coordinate validation, business rules,
repositories and database transactions.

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

The ui.py module provides ten HTML page routes.

### templates/

Contains Jinja HTML templates.

The ui_placeholder.html file provides temporary
login, logout, navigation and authorization
functionality for integration testing.

The final frontend implementation is maintained
by the frontend developer.

### static/

Reserved for frontend stylesheets, JavaScript
files, images and other static resources.

### auth.py

Provides Flask-Login initialization and
role-based API authorization.

### extensions.py

Defines the shared SQLAlchemy and Flask-Login
extension instances.

### __init__.py

Contains the application factory, database
initialization and blueprint registration.

## Backend Development Milestones

| Milestone | Commit |
|-----------|--------|
| Flask skeleton and database models | c1ed1ee |
| Demonstration data | dd3a650 |
| Repositories and transactions | d6dd098 |
| Business services | eadc1e2 |
| Authentication and authorization | 762c449 |
| Complete JSON API | 81e92e5 |
| HTML routes and UI tests | 7e458c9 |
| Advanced testing and testing report | b5f6b1c |

These milestones were implemented with AI-assisted
development guidance, local execution, debugging,
testing and Git version control.

## Verified Backend Baseline

- Seven database tables.
- Nineteen JSON API endpoints.
- Ten HTML page routes.
- 190 passing automated tests.
- Zero failed automated tests.
- 99.15% Python statement coverage.
- No detected SQLite foreign key violations.

Baseline date: 3 December 2026.

## Integration Documentation

See:

- [Main Project README](../README.md)
- [API Documentation](../docs/api_examples.md)
- [Software Testing Report](../docs/testing/TEST_REPORT.md)
- [AI Usage Log](../docs/ai-usage/AI_USAGE_LOG.md)

## Remaining Integration Work

The final frontend must be connected to the
existing JSON API endpoints and HTML page routes.

Changes to route names, API response structures
and access-control behavior should be coordinated
between the backend and frontend developers.

After frontend integration, the complete system
must undergo regression and acceptance testing.
