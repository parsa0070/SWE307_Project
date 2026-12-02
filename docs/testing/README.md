
# StockSense Testing Documentation

Test cases and results

Responsible student: Parsa Khaleghirad

Role: Backend Developer and Test Engineer

## Recorded Testing Baseline

Date: 3 December 2026

| Metric | Result |
|--------|-------:|
| Total automated tests | 190 |
| Passed | 190 |
| Failed | 0 |
| Test pass rate | 100% |
| Python statement coverage | 99.15% |
| Covered statements | 932/940 |
| Foreign key violations | 0 |

## Testing Scope

- Authentication and authorization.
- Product and catalog management.
- Stock movement operations.
- Low-stock detection.
- Purchase order workflows.
- Transaction rollback.
- Stock reporting.
- HTML page route permissions.
- Input validation and edge cases.

## Detailed Report

[Software Testing Report](TEST_REPORT.md)

## Running Tests

From the project root, activate the virtual
environment and execute:

    python -m pytest -v

For coverage analysis:

    python -m pip install -r requirements-dev.txt

    python -m pytest --cov=app --cov-report=term-missing --cov-report=html:htmlcov -v

The automated test files are maintained in
the tests directory.

## Remaining Testing Work

Final frontend integration and system acceptance
testing must be conducted after the frontend
implementation is available.

Statement coverage does not guarantee that
all branches, execution paths or concurrency
conditions have been verified.
