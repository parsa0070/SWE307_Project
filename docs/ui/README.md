# UX/UI design (owner: Umut)

This folder holds the user-experience and interface design for StockSense.

## Contents (add files as they are finished)
| File | What it is |
|---|---|
| `wireframes/` | Rough layouts of the main screens (login, dashboard, products, stock in/out, alerts, orders, report) |
| `user_flow.drawio.png` | User-flow diagram: login → dashboard → record a sale → low-stock alert → create supplier order → mark Sent → receive delivery |
| `screenshots/` | Screenshots of the finished pages, used in report section 5.12 |

## Design rules
- Bootstrap 5, simple and clean, mobile friendly
- Colors: primary #1C7ED6, success #2F9E44, warning #F08C00, danger #E03131
- Low stock is shown with a red badge
- Staff sees fewer menu items than admin

## Screens and who can see them
| Screen | Page | Admin | Staff |
|---|---|---|---|
| Login | /ui/login | yes | yes |
| Dashboard | /ui/dashboard | yes | yes |
| Products | /ui/products | yes (edit) | yes (view) |
| Stock in/out | /ui/stock | yes | yes |
| Low-stock alerts | /ui/alerts | yes | yes |
| Suppliers and categories | /ui/suppliers | yes | no |
| Orders | /ui/orders, /ui/orders/new, /ui/orders/<id> | yes | no |
| Stock report | /ui/report | yes | no |
