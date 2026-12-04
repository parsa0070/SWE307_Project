
# StockSense UX/UI Design and Integration

Istinye University | SWE307 | Group 17

## 1. Responsibilities

Original frontend design and user experience:

- Umut

Frontend adaptation, Flask API integration and testing:

- Parsa Khaleghirad

The original frontend design was adapted to communicate
with the existing Flask backend while preserving
the layered architecture and role-based authorization.

## 2. UI Technology Stack

| Component | Technology |
|-----------|------------|
| Page structure | HTML |
| Template engine | Jinja2 |
| Styling framework | Bootstrap 5 |
| Additional styling | Custom CSS |
| Client-side behavior | JavaScript |
| API communication | Fetch API |
| Authentication | Flask-Login session cookies |
| Backend | Flask |
| Database | SQLite |

## 3. Frontend Implementation Files

    app/templates/ui_placeholder.html

    app/static/stocksense/app.js

    app/static/stocksense/style.css

The original template filename was retained for
compatibility with the established Flask UI routes.

## 4. Design Rules

The original design guidelines include:

- Bootstrap 5.
- Simple and clean interface.
- Mobile-friendly layouts.
- Consistent navigation.
- Role-based feature visibility.
- Visually distinguishable low-stock warnings.

### Original Design Color Palette

| Purpose | Color |
|---------|-------|
| Primary | #1C7ED6 |
| Success | #2F9E44 |
| Warning | #F08C00 |
| Danger | #E03131 |

The integrated interface uses responsive styling
and supports horizontally scrollable tables
on narrow screens.

Staff users see fewer navigation items than
administrators.

## 5. Screens and User Permissions

| Screen | Route | Admin | Staff |
|--------|-------|-------|-------|
| Login | /ui/login | Yes | Yes |
| Dashboard | /ui/dashboard | Yes | Yes |
| Products | /ui/products | Full management | Read-only |
| Stock in/out | /ui/stock | Yes | Yes |
| Low-stock alerts | /ui/alerts | Yes | Yes |
| Suppliers and categories | /ui/suppliers | Full management | Read-only |
| Purchase orders | /ui/orders | Yes | No |
| New purchase order | /ui/orders/new | Yes | No |
| Purchase order details | /ui/orders/{id} | Yes | No |
| Stock report | /ui/report | Yes | No |

Total: ten Flask HTML page routes.

The login page is publicly accessible.

The original UI design documentation restricted
supplier and category access to administrators.
The integrated implementation permits staff to
view supplier and category information while
restricting creation and deletion to administrators.

This reflects the implemented backend API and
authorization rules and remains subject to final
team acceptance review.

## 6. Main Interface Features

### 6.1 Login

- Email and password authentication.
- Validation messages.
- Invalid credential handling.
- Dashboard redirection after successful login.
- Session-based authentication.

### 6.2 Dashboard

Displays inventory information including:

- Total products.
- Total inventory units.
- Low-stock products.
- Out-of-stock products.

Administrator dashboards also display
purchase order statistics.

### 6.3 Product Management

Administrators can:

- View products.
- Search products.
- Create products.
- Edit product details.
- Delete eligible products.

Staff can view and search products.

Products with transaction history cannot be deleted.

### 6.4 Stock Management

Administrators and staff can:

- Select a product.
- Record incoming stock.
- Record outgoing stock.
- Specify transaction quantities.
- View operation results.

The backend rejects invalid quantities and
sales exceeding available inventory.

### 6.5 Low-Stock Alerts

Products are classified as low stock when:

    quantity <= reorder_level

Alerts identify inventory requiring replenishment.

### 6.6 Suppliers and Categories

Administrators can:

- View suppliers and categories.
- Create suppliers and categories.
- Delete unused suppliers and categories.

Staff have read-only access.

Deletion is rejected when dependent records exist.

### 6.7 Purchase Orders

Administrators can:

- View purchase orders.
- Create draft orders.
- Select a supplier.
- Add eligible products.
- Specify quantities and unit costs.
- Mark orders as Sent.
- Receive sent orders.
- Cancel eligible orders.
- View order details.

Marking an order as Sent changes its application
status. It does not send an external email.

### 6.8 Stock Reports

Administrator-only reports provide:

- Inventory quantities.
- Inventory value.
- Low-stock and out-of-stock counts.
- Stock movement history.
- Incoming and outgoing stock totals.
- Purchase order statistics.
- Stock movement filtering.

## 7. Representative User Flow

    Login
      |
      v
    Dashboard
      |
      v
    Record a sale
      |
      v
    Low-stock alert
      |
      v
    Administrator creates purchase order
      |
      v
    Draft
      |
      v
    Sent
      |
      v
    Receive delivery
      |
      v
    Inventory updated
      |
      v
    Stock report

This flow represents the implemented inventory
replenishment process.

Staff can perform stock operations, but purchase
order management requires administrator access.

## 8. Responsive Design Verification

Manual browser testing was performed in
Google Chrome.

| Scenario | Result |
|----------|--------|
| Desktop dashboard | PASS |
| Desktop product management | PASS |
| Desktop supplier management | PASS |
| Desktop purchase orders | PASS |
| Desktop stock reporting | PASS |
| Mobile dashboard layout | PASS |
| Mobile two-column statistics | PASS |
| Mobile navigation visibility | PASS |
| Mobile product table scrolling | PASS |
| Mobile Edit and Delete button accessibility | PASS |
| Mobile logout visibility | PASS |

Mobile verification used Chrome Developer Tools:

- Simulated device: iPhone 12 Pro.
- Viewport: 390 x 844.

Physical mobile device testing and comprehensive
cross-browser verification remain outstanding.

## 9. Frontend Authorization Verification

The interface hides administrator-only features
from staff users.

Server-side authorization remains authoritative.

Staff cannot bypass restricted functionality
by manually entering protected page URLs.

Recorded authorization behavior:

| Scenario | Expected Behavior |
|----------|-------------------|
| Guest accesses protected HTML page | Login redirection |
| Guest accesses protected API | HTTP 401 |
| Staff accesses administrator-only API | HTTP 403 |
| Staff accesses administrator-only page | Permission Denied |
| Administrator accesses authorized page | Access granted |

## 10. Manual Testing Environment

The isolated frontend server is started using:

    python run_frontend_test.py

Frontend testing address:

    http://127.0.0.1:5001/ui/login

Frontend testing database:

    instance/stocksense_frontend_test.db

Original demonstration database:

    instance/stocksense.db

Both databases are excluded from Git.

Manual frontend testing transactions were isolated
from the original demonstration database.

## 11. Integration Milestones

| Milestone | Commit |
|-----------|--------|
| Frontend design and authentication | b3191a1 |
| Dashboard and low-stock alerts | d108f44 |
| Product management | 0f4a359 |
| Stock operations | c2888d6 |
| Supplier and category management | a3cbd32 |
| Purchase order management | 79f0809 |
| Stock reporting | b2c567d |
| Jinja2 and responsive Bootstrap integration | ec9e2ea |
| Final edge-case testing | 337f744 |

Development branch: frontend-integration.

## 12. Verified Testing Baseline

Date: 4 December 2026.

| Metric | Result |
|--------|-------:|
| Automated tests | 217 |
| Passed tests | 217 |
| Failed tests | 0 |
| Python statement coverage | 100% |
| Covered Python statements | 1003/1003 |
| Integrated Flask UI routes | 10 |
| Domain JSON API endpoints | 21 |

Python statement coverage does not measure
JavaScript execution coverage or HTML template
coverage.

## 13. UI Documentation Artifacts

The intended UI documentation artifacts include:

| File or Directory | Purpose |
|-------------------|---------|
| wireframes/ | Original screen design wireframes |
| user_flow.drawio.png | User-flow diagram |
| screenshots/ | Final application screenshots |

These artifacts should be added or reviewed
in coordination with the original UI designer.

Their presence must be verified before
final submission.

## 14. Related Documentation

- [Main Project README](../../README.md)
- [Application Documentation](../../app/README.md)
- [API Documentation](../api_examples.md)
- [Software Testing Report](../testing/TEST_REPORT.md)
- [AI Usage Log](../ai-usage/AI_USAGE_LOG.md)

## 15. Remaining Verification

- Final team acceptance testing.
- Comprehensive cross-browser verification.
- Physical mobile device testing.
- Automated JavaScript coverage.
- Accessibility review.
- Final design and architecture alignment.
- Collection of final interface screenshots.
- Team approval before merging into main.

The integrated frontend has passed the recorded
manual browser scenarios and backend regression
suite.

These results do not establish complete frontend
correctness or production readiness.
