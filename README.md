
# SWE307_Project

# StockSense: Small Business Inventory and Order Tracking System

Software Systems Analysis and Design Project

Istinye University | SWE307 | Group 17

## 1. Project Overview

StockSense is a web-based inventory and purchase
order management system designed for a single
small business, such as a grocery store or cafe.

The system helps authorized users manage products,
monitor inventory quantities, record deliveries
and sales, identify low-stock products, manage
supplier purchase orders and generate stock reports.

The application uses a layered backend architecture
to separate presentation, business logic,
data access and database responsibilities.

## 2. Project Status

The current backend implementation includes:

- Seven relational database tables.
- Administrator and staff authentication.
- Role-based authorization.
- Nineteen JSON API endpoints.
- Ten HTML page routes.
- Product and catalog management.
- Incoming and outgoing stock operations.
- Low-stock alerts.
- Supplier purchase order management.
- Transaction rollback support.
- Inventory and order reporting.
- Automated testing and coverage analysis.
- API and testing documentation.

The final recorded backend testing baseline is:

| Metric | Result |
|--------|-------:|
| Automated tests | 190 |
| Passed tests | 190 |
| Failed tests | 0 |
| Test pass rate | 100% |
| Python statement coverage | 99.15% |
| Covered statements | 932/940 |
| Database tables | 7 |
| JSON API endpoints | 19 |
| HTML page routes | 10 |

Testing baseline date: 3 December 2026.

The final frontend implementation and integrated
system testing remain separate development tasks.

## 3. Main Features

### 3.1 Authentication

- Secure password hashing.
- Session-based login and logout.
- Administrator and staff user roles.
- Protected API endpoints and HTML pages.

### 3.2 Product Management

- View and search products.
- Create, update and delete products.
- Assign categories and suppliers.
- Maintain unique product SKUs.
- Define product prices and reorder levels.
- Prevent deletion of products with transaction
  history.

### 3.3 Inventory Management

- Record incoming stock.
- Record outgoing stock.
- Prevent sales exceeding available inventory.
- Maintain stock movement history.
- Associate transactions with authenticated users.

### 3.4 Low-Stock Alerts

A product is classified as low stock when:

    quantity <= reorder_level

Products requiring replenishment can be
retrieved through a dedicated API endpoint.

### 3.5 Purchase Order Management

Administrators can:

- Create draft purchase orders.
- Add supplier products to orders.
- Send purchase orders.
- Cancel eligible orders.
- Receive sent purchase orders.

Supported status transitions:

    Draft -> Sent -> Received
    Draft -> Cancelled
    Sent -> Cancelled

Receiving an order updates the inventory and
records incoming stock movements within a
single database transaction.

### 3.6 Stock Reporting

The reporting functionality provides:

- Total number of products.
- Total inventory units.
- Inventory value.
- Low-stock product count.
- Out-of-stock product count.
- Incoming and outgoing stock totals.
- Purchase order counts.
- Purchase order status summaries.
- Product and transaction details.

## 4. Technology Stack

| Component | Technology |
|-----------|------------|
| Programming language | Python |
| Backend framework | Flask |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Password hashing | Werkzeug |
| Template engine | Jinja |
| Frontend technology | HTML, CSS, JavaScript |
| Planned frontend styling | Bootstrap |
| Testing framework | pytest |
| Coverage analysis | pytest-cov, coverage.py |
| Version control | Git |
| Collaboration | GitHub |

The recorded development and testing environment
uses Python 3.12.3 on Windows 10.

## 5. Backend Architecture

The application follows a layered structure:

    Browser / API Client
              |
              v
    Flask Routes and HTML Templates
              |
              v
    Authentication and Authorization
              |
              v
    Business Services
              |
              v
    Repositories and Transaction Management
              |
              v
    SQLAlchemy Models
              |
              v
    SQLite Database

### Presentation Layer

Processes incoming HTTP requests, renders HTML
templates and returns JSON responses.

### Service Layer

Implements business rules, input validation,
inventory operations and purchase order logic.

### Repository Layer

Provides data retrieval and persistence operations.

### Model Layer

Defines database entities, relationships and
database constraints.

### Transaction Management

Coordinates database commits and rollbacks,
including atomic purchase order reception.

## 6. Database Entities

The database contains seven main entities:

| Entity | Purpose |
|--------|---------|
| User | Authentication and user roles |
| Category | Product classification |
| Supplier | Supplier information |
| Product | Inventory item information |
| StockMovement | Incoming and outgoing stock history |
| PurchaseOrder | Supplier purchase orders |
| PurchaseOrderItem | Products and quantities within orders |

SQLite foreign key enforcement is enabled.

## 7. Project Structure

    SWE307_Project/
    |
    |-- app/
    |   |-- models/
    |   |-- repositories/
    |   |-- routes/
    |   |-- services/
    |   |-- static/
    |   |-- templates/
    |   |-- auth.py
    |   |-- extensions.py
    |   |-- __init__.py
    |   |-- README.md
    |
    |-- docs/
    |   |-- ai-usage/
    |   |-- analysis/
    |   |-- architecture/
    |   |-- finance/
    |   |-- literature/
    |   |-- pm/
    |   |-- testing/
    |   |-- ui/
    |   |-- api_examples.md
    |
    |-- tests/
    |-- config.py
    |-- requirements.txt
    |-- requirements-dev.txt
    |-- run.py
    |-- seed.py
    |-- README.md
    |-- .gitignore

The instance directory is created locally for
the SQLite database and is excluded from Git.

The static directory is reserved for frontend
assets and may initially be empty.

## 8. Installation Instructions

### 8.1 Prerequisites

Install the following software:

- Python 3.12
- Git
- A suitable code editor, such as Visual Studio Code

Verify Python and Git availability:

    python --version

    git --version

### 8.2 Clone the Repository

    git clone https://github.com/parsa0070/SWE307_Project.git

    cd SWE307_Project

For existing contributors, retrieve the latest
main branch after preserving any local work:

    git pull origin main

### 8.3 Create a Virtual Environment

    python -m venv .venv

### 8.4 Activate the Virtual Environment

Windows Command Prompt:

    .venv\Scripts\activate.bat

macOS or Linux:

    source .venv/bin/activate

### 8.5 Install Dependencies

    python -m pip install -r requirements.txt

To install additional coverage testing tools:

    python -m pip install -r requirements-dev.txt

Verify dependency compatibility:

    python -m pip check

### 8.6 Initialize the Demonstration Database

    python seed.py

The seed script creates the initial demonstration
accounts, categories, suppliers and inventory data.

The SQLite database is stored locally under:

    instance/stocksense.db

### 8.7 Start the Application

    python run.py

The application is available at:

    http://127.0.0.1:5000

Open the login page:

    http://127.0.0.1:5000/ui/login

Health-check endpoint:

    http://127.0.0.1:5000/health

To stop the development server, press Ctrl+C.

## 9. Demonstration Accounts

| Role | Email | Password |
|------|-------|----------|
| Administrator | admin@stocksense.test | Admin123! |
| Staff | staff@stocksense.test | Staff123! |

These credentials are intended only for local
academic demonstration and testing.

Do not use them in a production environment.

## 10. User Permissions

| Operation | Admin | Staff |
|-----------|-------|-------|
| Login and logout | Yes | Yes |
| View products | Yes | Yes |
| Search products | Yes | Yes |
| Create products | Yes | No |
| Update products | Yes | No |
| Delete products | Yes | No |
| View categories | Yes | Yes |
| Create categories | Yes | No |
| View suppliers | Yes | Yes |
| Create suppliers | Yes | No |
| Record incoming stock | Yes | Yes |
| Record outgoing stock | Yes | Yes |
| View low-stock alerts | Yes | Yes |
| Manage purchase orders | Yes | No |
| View stock reports | Yes | No |

Backend authorization is authoritative.

Hiding frontend elements does not replace
server-side permission checks.

## 11. API Endpoints

| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /login | Public |
| POST | /logout | Admin, Staff |
| GET | /me | Admin, Staff |
| GET | /products | Admin, Staff |
| POST | /products | Admin |
| PUT | /products/{id} | Admin |
| DELETE | /products/{id} | Admin |
| GET | /categories | Admin, Staff |
| POST | /categories | Admin |
| GET | /suppliers | Admin, Staff |
| POST | /suppliers | Admin |
| POST | /stock/in | Admin, Staff |
| POST | /stock/out | Admin, Staff |
| GET | /alerts/low-stock | Admin, Staff |
| GET | /orders | Admin |
| POST | /orders | Admin |
| PUT | /orders/{id}/status | Admin |
| POST | /orders/{id}/receive | Admin |
| GET | /reports/stock | Admin |

Authentication uses session cookies.

Detailed request and response examples are
available in:

[API Documentation](docs/api_examples.md)

## 12. HTML Page Routes

| Page | Route |
|------|-------|
| Login | /ui/login |
| Dashboard | /ui/dashboard |
| Products | /ui/products |
| Stock Management | /ui/stock |
| Low-Stock Alerts | /ui/alerts |
| Suppliers | /ui/suppliers |
| Purchase Orders | /ui/orders |
| New Purchase Order | /ui/orders/new |
| Purchase Order Details | /ui/orders/{id} |
| Stock Report | /ui/report |

The current shared placeholder template supports
authentication, logout, navigation and permission
verification.

The final frontend developer can integrate
dedicated templates with the existing routes
and JSON API endpoints.

## 13. Automated Testing

Run the complete test suite:

    python -m pytest -v

Run the suite with code coverage:

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov -v

Open the generated HTML coverage report on Windows:

    start htmlcov\index.html

The recorded testing baseline is:

    190 passed

    Statement coverage: 99%

The exact statement coverage is 99.15%.

Tests use isolated in-memory SQLite databases.

The automated tests do not require the local
demonstration database to be modified.

For detailed testing methodology, functional
verification and known limitations, see:

[Software Testing Report](docs/testing/TEST_REPORT.md)

## 14. Demonstration Data

The verified initial demonstration database
contains:

| Record Type | Quantity |
|-------------|---------:|
| Users | 2 |
| Categories | 3 |
| Suppliers | 2 |
| Products | 15 |
| Low-stock products | 6 |
| Stock movements | 0 |
| Purchase orders | 0 |

These counts describe the initial demonstration
state before inventory transactions.

## 15. Project Documentation

- [API Documentation](docs/api_examples.md)
- [Architecture Documentation](docs/architecture/README.md)
- [Architecture Diagram](docs/architecture/01_architecture.drawio.png)
- [Entity Relationship Diagram](docs/architecture/02_ER.drawio.png)
- [Domain Class Diagram](docs/architecture/03_ClassDiagram_DomainClasses.drawio.png)
- [Services and Repositories Diagram](docs/architecture/04_ClassDiagram_ServicesRepositories.drawio.png)
- [Login Sequence Diagram](docs/architecture/05_Sequence_Login.drawio.png)
- [API Design Table](docs/architecture/API_table.docx)
- [Testing Report](docs/testing/TEST_REPORT.md)
- [Project Management](docs/pm/README.md)
- [UI Documentation](docs/ui/README.md)
- [AI Usage Log](docs/ai-usage/AI_USAGE_LOG.md)

Architecture diagrams are maintained by the
architecture team member and require coordination
with the implemented application.

## 16. Development Workflow

Before beginning new development, inspect the
working tree:

    git status

Retrieve remote changes:

    git fetch origin

Review remote contributions before merging.

After implementing a change:

1. Execute the relevant tests.
2. Execute regression tests when appropriate.
3. Review changed files.
4. Stage the intended files.
5. Create a descriptive commit.
6. Check for remote changes.
7. Push the verified contribution.

Avoid force-pushing shared branches.

Generated databases, virtual environments,
coverage reports and Python cache files are
excluded from version control.

## 17. Known Limitations

The current implementation is intended for
academic development and local demonstration.

Remaining verification and development concerns:

- Final frontend integration.
- System-level acceptance testing.
- Concurrent stock transactions.
- Concurrent purchase order reception.
- Production security hardening.
- Persistent secret-key configuration.
- CSRF protection and deployment configuration.
- Performance and load testing.
- Cross-browser compatibility.
- Review against the latest architecture diagrams.

The recorded 100% automated test pass rate and
99.15% statement coverage do not establish
complete system correctness.

Coverage measures Python statements within
the app package, not frontend JavaScript,
HTML templates or the complete repository.

## 18. Team Responsibilities

Application development:

- Parsa Khaleghirad: Backend development and testing.
- Umut: Frontend development.

Architecture, design diagrams and API design:

- Parsa Payamehr.

Other team responsibilities are maintained in
the corresponding project documentation and
the final team contribution matrix.

## 19. Academic and AI Usage Transparency

StockSense is developed as a university
Software Systems Analysis and Design project.

AI-assisted development activities are recorded
in the shared AI usage log.

Team members are responsible for reviewing,
testing, understanding and explaining their
individual contributions.

## 20. Conclusion

StockSense provides an implemented backend
foundation for small-business inventory and
purchase order management.

The backend includes authentication,
authorization, inventory operations, purchase
order workflows, reporting, API documentation,
HTML route infrastructure and extensive
automated testing.

The application is ready for final frontend
integration and subsequent system-level
verification.
