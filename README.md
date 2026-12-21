# order-shop

A small Japanese web shop (ミライ堂ストア). Python standard library only.

## Run

The app must live in a git repository (`/version` reports `git rev-parse HEAD`).

```bash
SHOP_PASSWORD=<password> SHOP_ACCOUNTS=a@example.com,b@example.com python app.py 8100
```

- `SHOP_PASSWORD` (required): password shared by all accounts.
- `SHOP_ACCOUNTS` (required): comma-separated emails that may log in. The session name is the part before `@`.
- `SHOP_LATENCY_MS` (optional): every page except `/version` answers that many milliseconds late.

It listens on `127.0.0.1` only and never logs requests.

## Pages

| Path | What |
|---|---|
| `/login` (GET, POST) | login form; success goes to `/home` |
| `/home` | product list |
| `/products/<n>` | product page with quantity form |
| `/cart/add` (POST) | sets the quantity of a product in this login's cart |
| `/cart` | cart lines and subtotal |
| `/order/new` | order summary with VAT and total (empty cart redirects to `/cart`) |
| `/orders/1` | a delivered order and the cancellation fee rule |
| `/version` | `{"version", "commit"}` |

Every page except `/login` and `/version` needs the session cookie set by login.

## Files

- `app.py`: HTTP server, sessions, carts, routing.
- `pricing.py`: VAT rate, order totals, cancellation fee.
- `catalog.py`: store name, products, illustrations.
- `views.py`: HTML of every page.
