
# StockSense: Small Business Inventory and Order Tracking System

Software Systems Analysis and Design Project

**Istinye University | SWE307 | Group 17**

## 1. Project Overview

StockSense is a web-based inventory and purchase order management system designed for a single small business, such as a grocery store or cafe.

The system helps authorized users manage products, monitor inventory quantities, record deliveries and sales, identify low-stock products, manage supplier purchase orders and generate stock reports.

The application follows a layered architecture that separates presentation, business logic, data access and database responsibilities.

## 2. Project Status

The integrated application includes:

- Seven relational database tables.
- Administrator and staff authentication.
- Session-based role authorization.
- Twenty-one domain JSON API endpoints.
- Ten Flask HTML page routes.
- Integrated Jinja2 and Bootstrap 5 frontend.
- Responsive desktop and mobile layouts.
- Product, category and supplier management.
- Incoming and outgoing stock operations.
- Automatic low-stock detection.
- Supplier purchase order management.
- Transaction rollback support.
- Inventory and order reporting.
- Automated testing and coverage analysis.

### Verified Testing Baseline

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
| Database tables | 7 |
| Domain JSON API endpoints | 21 |
| HTML page routes | 10 |
| Test execution time | 65.26 seconds |

Testing baseline date: 4 December 2026.

Verified testing commit: `337f744`.

Frontend integration commit: `ec9e2ea`.

Development branch: `frontend-integration`.

The integrated implementation has passed the recorded automated regression suite and manual browser scenarios. Final team acceptance and approval remain separate activities.

## 3. Main Features

### 3.1 Authentication

- Secure password hashing using Werkzeug.
- Session-based login and logout.
- Administrator and staff user roles.
- Protected API endpoints and HTML pages.
- Role-based navigation.
- Server-side permission enforcement.

### 3.2 Product Management

Administrators can:

- Create, view, search, update and delete products.
- Assign categories and suppliers.
- Maintain unique product SKUs.
- Define unit prices and reorder levels.
- Manage categories and suppliers.

Staff users can view and search products and retrieve category and supplier information.

Products associated with transaction history cannot be deleted.

Categories containing products cannot be deleted.

Suppliers associated with products or purchase order history cannot be deleted.

### 3.3 Inventory Management

- Record incoming stock deliveries.
- Record outgoing stock sales.
- Reject non-positive stock quantities.
- Prevent sales exceeding available inventory.
- Maintain stock movement history.
- Associate transactions with authenticated users.
- Update inventory quantities after successful operations.

### 3.4 Low-Stock Alerts

A product is classified as low stock when:

    quantity <= reorder_level

The dashboard and alerts page display products requiring replenishment.

Products with zero quantity are identified as out of stock and are included in the low-stock count.

### 3.5 Purchase Order Management

Administrators can:

- Create draft purchase orders.
- Select suppliers and their products.
- Specify quantities and unit costs.
- Mark draft orders as Sent.
- Cancel eligible orders.
- Receive sent purchase orders.
- View order details and status history information.

Supported status transitions:

    Draft -> Sent -> Received
    Draft -> Cancelled
    Sent -> Cancelled

Receiving an order updates product quantities and records incoming stock movements within one database transaction.

Repeated reception of an already received order is rejected.

Marking an order as Sent changes its application status. It does not send an external email or communicate automatically with a supplier.

### 3.6 Stock Reporting

Administrator-only stock reporting provides:

- Total number of products.
- Total inventory units.
- Inventory value.
- Low-stock product count.
- Out-of-stock product count.
- Incoming and outgoing stock totals.
- Purchase order counts.
- Purchase order status summaries.
- Product and transaction details.
- Stock movement filtering in the interface.

Inventory value is calculated using current product quantities and stored unit prices. It is not a calculation of realized revenue or accounting profit.

### 3.7 Responsive User Interface

The integrated interface provides:

- Dashboard statistics.
- Product management forms.
- Stock delivery and sale forms.
- Low-stock alerts.
- Supplier and category management.
- Purchase order management.
- Stock reports.
- Role-based navigation.
- Horizontally scrollable tables on narrow screens.

Desktop layouts and selected mobile layouts were manually verified using Chrome Developer Tools.

## 4. Technology Stack

| Component | Technology |
|-----------|------------|
| Programming language | Python |
| Backend framework | Flask |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Password hashing | Werkzeug |
| Template engine | Jinja2 |
| Frontend | HTML, CSS and JavaScript |
| Frontend styling | Bootstrap 5 and custom CSS |
| API communication | JavaScript Fetch API |
| Testing framework | pytest |
| Coverage analysis | pytest-cov and coverage.py |
| Version control | Git |
| Collaboration | GitHub |
| Development environment | Visual Studio Code |

The recorded development environment uses Python 3.12.3 on Windows 10.

## 5. Application Architecture

The application follows a layered architecture:

    Browser / User Interface
              |
              v
    Flask Routes and Jinja2 Templates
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

Processes incoming HTTP requests, renders HTML templates and returns JSON responses.

The frontend communicates with the Flask API using same-origin JavaScript requests.

### Service Layer

Implements business rules, input validation, stock operations, purchase order logic and reporting.

### Repository Layer

Provides database retrieval and persistence operations.

### Model Layer

Defines database entities, relationships and database constraints.

### Transaction Management

Coordinates database commits and rollbacks.

Purchase order reception is performed atomically to prevent partially completed inventory updates.

## 6. Database Entities

| Entity | Purpose |
|--------|---------|
| User | Authentication and user roles |
| Category | Product classification |
| Supplier | Supplier information |
| Product | Inventory item information |
| StockMovement | Incoming and outgoing stock history |
| PurchaseOrder | Supplier purchase orders |
| PurchaseOrderItem | Products and quantities within orders |

SQLite foreign key enforcement is enabled by the application.

Read-only integrity checks of both demonstration and frontend testing databases returned:

    Integrity: [('ok',)]
    Foreign key violations: []

## 7. Project Structure

    SWE307_Project/
    |
    |-- app/
    |   |-- models/
    |   |-- repositories/
    |   |-- routes/
    |   |-- services/
    |   |-- static/
    |   |   |-- stocksense/
    |   |       |-- app.js
    |   |       |-- style.css
    |   |-- templates/
    |   |   |-- ui_placeholder.html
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
    |-- run_frontend_test.py
    |-- seed.py
    |-- README.md
    |-- .gitignore

The instance directory is created locally for SQLite databases and excluded from Git.

The existing ui_placeholder.html filename is retained for compatibility with the established Flask UI routes. It now serves the integrated frontend.

## 8. Installation Instructions

### 8.1 Prerequisites

Install:

- Python 3.12
- Git
- A suitable code editor, such as Visual Studio Code
- A modern web browser

Verify installation:

    python --version

    git --version

### 8.2 Clone the Repository

    git clone https://github.com/parsa0070/SWE307_Project.git

    cd SWE307_Project

To access the integrated development version before it is merged into main:

    git switch frontend-integration

Existing contributors should inspect and preserve local changes before retrieving remote updates.

### 8.3 Create a Virtual Environment

    python -m venv .venv

### 8.4 Activate the Virtual Environment

Windows Command Prompt:

    .venv\Scripts\activate.bat

macOS or Linux:

    source .venv/bin/activate

### 8.5 Install Dependencies

    python -m pip install -r requirements.txt

Install additional testing dependencies:

    python -m pip install -r requirements-dev.txt

Verify dependency compatibility:

    python -m pip check

Expected result:

    No broken requirements found.

### 8.6 Initialize the Demonstration Database

For a fresh installation:

    python seed.py

The seed script initializes demonstration accounts, categories, suppliers and inventory data.

The SQLite database is stored locally at:

    instance/stocksense.db

Do not reinitialize an existing database containing information that must be preserved.

### 8.7 Start the Application

    python run.py

Application address:

    http://127.0.0.1:5000

Login page:

    http://127.0.0.1:5000/ui/login

Health-check endpoint:

    http://127.0.0.1:5000/health

Press Ctrl+C to stop the development server.

Internet access may be required to load Bootstrap resources delivered through the CDN.

### 8.8 Isolated Frontend Testing Environment

A separate Flask runner is available for manual frontend testing.

Stop the application servers before copying the database.

For a new testing database on Windows CMD:

    copy /-Y instance\stocksense.db instance\stocksense_frontend_test.db

Do not overwrite an existing testing database if its test evidence must be retained.

Start the isolated testing server:

    python run_frontend_test.py

Testing login page:

    http://127.0.0.1:5001/ui/login

The testing environment uses:

    instance/stocksense_frontend_test.db

It also uses a separate session cookie name.

Automated tests use isolated in-memory SQLite databases rather than either persistent demonstration database.

## 9. Demonstration Accounts

| Role | Email | Password |
|------|-------|----------|
| Administrator | admin@stocksense.test | Admin123! |
| Staff | staff@stocksense.test | Staff123! |

These credentials are intended exclusively for local academic demonstration and testing.

Do not use demonstration credentials in production.

## 10. User Permissions

| Operation | Admin | Staff |
|-----------|-------|-------|
| Login and logout | Yes | Yes |
| View dashboard | Yes | Yes |
| View products | Yes | Yes |
| Search products | Yes | Yes |
| Create products | Yes | No |
| Update products | Yes | No |
| Delete products | Yes | No |
| View categories | Yes | Yes |
| Create categories | Yes | No |
| Delete unused categories | Yes | No |
| View suppliers | Yes | Yes |
| Create suppliers | Yes | No |
| Delete unused suppliers | Yes | No |
| Record incoming stock | Yes | Yes |
| Record outgoing stock | Yes | Yes |
| View low-stock alerts | Yes | Yes |
| Manage purchase orders | Yes | No |
| View stock reports | Yes | No |

Backend authorization is authoritative.

Hiding frontend elements does not replace server-side permission checks.

Unauthenticated requests to protected JSON APIs return HTTP 401.

Unauthorized staff requests to administrator-only operations return HTTP 403.

Unauthenticated visitors to protected HTML pages are redirected to the login page.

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

The root endpoint, health-check endpoint and static resource route are counted separately.

Authentication uses session cookies.

Detailed request and response examples:

[API Documentation](docs/api_examples.md)

## 12. HTML Page Routes

| Page | Route | Access |
|------|-------|--------|
| Login | /ui/login | Public |
| Dashboard | /ui/dashboard | Admin, Staff |
| Products | /ui/products | Admin, Staff |
| Stock Management | /ui/stock | Admin, Staff |
| Low-Stock Alerts | /ui/alerts | Admin, Staff |
| Suppliers | /ui/suppliers | Admin, Staff |
| Purchase Orders | /ui/orders | Admin |
| New Purchase Order | /ui/orders/new | Admin |
| Purchase Order Details | /ui/orders/{id} | Admin |
| Stock Report | /ui/report | Admin |

All ten Flask UI routes are connected to the integrated frontend.

The interface uses Jinja2 templates, Bootstrap 5, custom CSS and JavaScript.

Supplier and category management is read-only for staff users.

## 13. Automated Testing

The automated suite includes:

- Unit testing.
- Service testing.
- API integration testing.
- Authentication testing.
- Authorization testing.
- Database transaction testing.
- HTML route testing.
- Negative and edge-case testing.
- Category and supplier deletion testing.
- Regression testing.

Run the complete test suite:

    python -m pytest -v

Run with coverage and enforce 100% statement coverage:

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov --cov-fail-under=100 -q

Verified result:

    TOTAL    1003    0    100%

    Required test coverage of 100% reached.
    Total coverage: 100.00%

    217 passed in 65.26s

Open the generated HTML coverage report on Windows:

    start htmlcov\index.html

### Testing Progression

| Development stage | Tests | Coverage |
|-------------------|------:|---------:|
| Initial backend testing | 134 | 93.09% |
| Advanced backend testing | 190 | 99.15% |
| Frontend integration and catalog deletion | 201 | 98.80% |
| Additional edge-case testing | 213 | 99.80% |
| Final verified regression | 217 | 100% |

The number of measured Python statements increased from 940 to 1003 during development.

Sixteen final edge-case tests were added in:

    tests/test_final_edge_cases.py

These tests verify defensive behavior including invalid session identifiers, invalid credentials, prohibited order transitions, simulated database integrity errors, missing users, empty purchase orders and service delegation.

The reported coverage measures Python statements within the app package. It does not measure frontend JavaScript coverage or complete branch and path coverage.

Detailed testing report:

[Software Testing Report](docs/testing/TEST_REPORT.md)

## 14. Demonstration Data and Database Isolation

| Record Type | Original Database | Testing Database |
|-------------|------------------:|-----------------:|
| Users | 2 | 2 |
| Categories | 3 | 3 |
| Suppliers | 2 | 2 |
| Products | 15 | 15 |
| Stock movements | 0 | 6 |
| Purchase orders | 0 | 2 |
| Purchase order items | 0 | 3 |

Both databases passed SQLite integrity checks with zero detected foreign key violations.

### Verified Frontend Testing State

| Metric | Result |
|--------|-------:|
| Products | 15 |
| Total inventory units | 234 |
| Low-stock products | 5 |
| Out-of-stock products | 1 |
| Stock movements | 6 |
| Incoming stock units | 60 |
| Outgoing stock units | 45 |
| Purchase orders | 2 |
| Received orders | 1 |
| Cancelled orders | 1 |
| Draft orders | 0 |
| Sent orders | 0 |

These results describe the recorded frontend testing database after manual inventory and purchase order scenarios.

The original demonstration database retained its initial record counts.

Both persistent databases are excluded from version control.

## 15. Project Documentation

- [Application Documentation](app/README.md)
- [API Documentation](docs/api_examples.md)
- [Architecture Documentation](docs/architecture/README.md)
- [Architecture Diagram](docs/architecture/01_architecture.png)
- [Entity Relationship Diagram](docs/architecture/02_ER.png)
- [Domain Class Diagram](docs/architecture/03_ClassDiagram_DomainClasses.png)
- [Services and Repositories Diagram](docs/architecture/04_ClassDiagram_ServicesRepositories.png)
- [Login Sequence Diagram](docs/architecture/05_Sequence_Login.png)
- [Sale Sequence Diagram](docs/architecture/06_Sequence_Sale.png)
- [Purchase Order Sequence Diagram](docs/architecture/07_Sequence_Order.png)
- [Purchase Order State Machine](docs/architecture/08_StateMachine_Order.png)
- [Stock Level State Machine](docs/architecture/09_StateMachine_StockLevel.png)
- [Component Diagram](docs/architecture/10_Component.png)
- [Deployment Diagram](docs/architecture/11_Deployment.png)
- [API Design Table](docs/architecture/API_table.docx)
- [Testing Documentation](docs/testing/README.md)
- [Software Testing Report](docs/testing/TEST_REPORT.md)
- [Project Management](docs/pm/README.md)
- [UI Documentation](docs/ui/README.md)
- [AI Usage Log](docs/ai-usage/AI_USAGE_LOG.md)

Architecture diagrams and other team documents are maintained by their responsible contributors.

The implemented system should be reviewed against the final approved architecture and requirements documents.

## 16. Development Workflow

Before beginning development:

    git status

Retrieve remote references:

    git fetch origin

Review contributions before integrating changes.

After implementing a change:

1. Execute relevant tests.
2. Execute regression tests.
3. Review changed files.
4. Check for formatting problems.
5. Stage only intended files.
6. Create a descriptive commit.
7. Check remote branch status.
8. Push verified changes.

The integrated development branch is:

    frontend-integration

Integration into main requires team review and approval.

Avoid force-pushing shared branches.

### Integration Milestones

| Milestone | Commit |
|-----------|--------|
| Frontend design and authentication | b3191a1 |
| Dashboard and low-stock alerts | d108f44 |
| Product management and isolated testing | 0f4a359 |
| Stock in/out operations | c2888d6 |
| Supplier and category management | a3cbd32 |
| Purchase order management | 79f0809 |
| Stock reporting | b2c567d |
| Jinja2 and responsive Bootstrap integration | ec9e2ea |
| Final edge-case tests and 100% coverage | 337f744 |

Generated databases, virtual environments, coverage reports and Python cache files are excluded from version control.

## 17. Known Limitations

StockSense is intended for academic development and local demonstration.

Remaining limitations and verification activities include:

- Formal team acceptance testing.
- Concurrent stock transactions.
- Concurrent purchase order reception.
- Production security hardening.
- Persistent production secret-key configuration.
- CSRF protection.
- Deployment configuration.
- Performance and load testing.
- Comprehensive cross-browser compatibility.
- Physical mobile device testing.
- Automated frontend JavaScript coverage.
- Complete branch and path coverage.
- Review against final approved architecture diagrams.
- External supplier communication is not implemented.

The recorded 100% automated test pass rate and 100% Python statement coverage do not establish complete software correctness.

Some defensive test scenarios use controlled exception simulation and mocked repository responses.

Coverage excludes JavaScript, HTML templates and files outside the measured app package.

## 18. Team Responsibilities

### Backend Development and Testing

Parsa Khaleghirad:

- Database implementation.
- Backend architecture implementation.
- Models, repositories and business services.
- Authentication and authorization.
- JSON API development.
- Transaction management.
- Flask HTML route implementation.
- Frontend adaptation and backend integration.
- Automated software testing.
- Regression and coverage verification.
- Database integrity verification.
- Technical documentation.

### Frontend Design

Umut:

- Original frontend design.
- User interface and user experience contributions.

The original frontend design was adapted to communicate with the existing Flask backend while preserving the application architecture and role-based access controls.

### Architecture and Design

Parsa Payamehr:

- Architecture diagrams.
- Software design.
- Technical architecture and API design documentation.

Other team responsibilities are maintained in the corresponding project documentation and final contribution matrix.

## 19. Academic and AI Usage Transparency

StockSense is developed as a university Software Systems Analysis and Design project.

AI-assisted activities include source code development, debugging, frontend adaptation, automated test preparation, coverage interpretation and documentation.

These activities are recorded in:

[AI Usage Log](docs/ai-usage/AI_USAGE_LOG.md)

Team members are responsible for reviewing, executing, testing, understanding and explaining their individual contributions.

Recorded test results were obtained through local execution in the development environment.

## 20. Conclusion

StockSense provides an integrated web-based solution for small-business inventory and purchase order management.

The application includes authentication, role-based authorization, product management, supplier and category management, inventory transactions, low-stock alerts, purchase order workflows, stock reports and a responsive frontend.

The verified testing baseline consists of:

- 217 passing automated tests.
- Zero failed automated tests.
- 100% Python statement coverage.
- 1003 covered Python statements.
- Zero missing statements.
- Twenty-one domain JSON API endpoints.
- Ten integrated Flask HTML page routes.
- Seven relational database tables.
- Zero detected SQLite foreign key violations.

The implementation is available on the frontend-integration development branch for final documentation, acceptance review and team approval.
