
# StockSense Testing Documentation

Software Systems Analysis and Design

Istinye University | SWE307 | Group 17

Responsible student: Parsa Khaleghirad

Role: Backend Developer and Test Engineer

## Recorded Testing Baseline

Date: 4 December 2026.

Verified testing commit: 337f744.

Development branch: frontend-integration.

| Metric | Result |
|--------|-------:|
| Total automated tests | 217 |
| Passed | 217 |
| Failed | 0 |
| Test setup errors | 0 |
| Test pass rate | 100% |
| Python statement coverage | 100% |
| Covered statements | 1003/1003 |
| Missing statements | 0 |
| Excluded statements | 0 |
| Measured Python modules | 33 |
| Foreign key violations | 0 |
| Regression execution time | 65.26 seconds |

## Testing Development History

| Development Stage | Tests | Coverage |
|-------------------|------:|---------:|
| Initial backend testing | 134 | 93.09% |
| Advanced backend testing | 190 | 99.15% |
| Frontend integration | 201 | 98.80% |
| Additional edge-case testing | 213 | 99.80% |
| Final verified regression | 217 | 100% |

The number of measured Python statements increased
from 940 to 1003 during application development.

## Testing Scope

- Authentication and authorization.
- Session user loading.
- Product and catalog management.
- Safe category and supplier deletion.
- Stock movement operations.
- Negative inventory prevention.
- Low-stock detection.
- Purchase order creation and validation.
- Purchase order status transitions.
- Purchase order reception and cancellation.
- Duplicate reception prevention.
- Transaction rollback.
- Stock reporting.
- HTML page route permissions.
- Input validation and edge cases.
- Controlled database exception handling.
- Frontend integration.
- Selected desktop browser scenarios.
- Simulated mobile responsiveness.
- Database integrity and isolation.

## Automated Test Files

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

Automated test source files are maintained in the
project's tests directory.

## Database Isolation

| Environment | Database |
|-------------|----------|
| Demonstration | instance/stocksense.db |
| Manual frontend testing | instance/stocksense_frontend_test.db |
| Automated testing | In-memory SQLite |

Both persistent SQLite databases passed read-only
integrity checks with zero foreign key violations.

The original demonstration database retained its
initial record counts.

Manual frontend transactions were recorded in
the separate frontend testing database.

Both persistent databases are excluded from Git.

## Manual Frontend Testing

The integrated frontend was tested using
Google Chrome.

Recorded manual scenarios included:

- Administrator and staff login.
- Role-based navigation.
- Product management.
- Stock deliveries and sales.
- Insufficient stock rejection.
- Low-stock alert updates.
- Supplier and category management.
- Purchase order creation and reception.
- Purchase order cancellation.
- Stock reporting.
- Restricted page access.
- Mobile dashboard layout.
- Horizontal product table scrolling.
- Logout.

Mobile responsiveness was verified using Chrome
Developer Tools with an iPhone 12 Pro simulation
at 390 x 844.

Physical mobile device testing was not performed.

## Detailed Reports

- [Software Testing Report](TEST_REPORT.md)
- [API Documentation](../api_examples.md)
- [Main Project README](../../README.md)
- [UI Documentation](../ui/README.md)
- [AI Usage Log](../ai-usage/AI_USAGE_LOG.md)

## Running Tests

From the project root, activate the virtual
environment on Windows:

    .venv\Scripts\activate.bat

Install project dependencies:

    python -m pip install -r requirements.txt

Install testing dependencies:

    python -m pip install -r requirements-dev.txt

Run all automated tests:

    python -m pytest -v

Run coverage analysis with a strict 100%
statement coverage requirement:

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov --cov-fail-under=100 -q

Recorded result:

    TOTAL    1003    0    100%

    Required test coverage of 100% reached.
    Total coverage: 100.00%

    217 passed in 65.26s

Open the HTML coverage report on Windows:

    start htmlcov\index.html

Execution time may vary by computer.

## Testing Artifacts

Generated testing artifacts include:

- .coverage
- htmlcov/
- .pytest_cache/

Generated coverage reports and cache files
are excluded from version control.

Test source code and testing documentation
are maintained in the Git repository.

## Remaining Testing Work

The integrated application has passed the
recorded automated regression suite and
selected manual browser scenarios.

Remaining verification activities include:

- Formal team acceptance testing.
- Comprehensive cross-browser testing.
- Physical mobile device testing.
- Automated JavaScript coverage.
- Complete branch and execution path coverage.
- Concurrent stock transaction testing.
- Concurrent purchase order reception testing.
- Performance and load testing.
- Production security verification.
- Review against approved architecture documents.

Some defensive scenarios use controlled
exception simulation and mocked repository
responses.

The verified 100% Python statement coverage
does not guarantee complete software
correctness or production readiness.

## Academic Transparency

AI assistance was used in test preparation,
debugging, coverage analysis, frontend
adaptation and documentation.

All reported automated test results were
obtained through local execution.

The responsible student reviewed the test
execution results and implementation behavior.
