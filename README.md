# Product Tracker

Stores products with a name, price, and description and lets callers update their prices.

## Run locally

From this project folder, install Flask and start the service.

```bash
python -m pip install -r requirements.txt
python product_tracker.py
```

The service listens at `http://127.0.0.1:5007` and creates `products.sqlite3` beside
the script on first launch. Keep `common.py` in the same folder as the script.

## Communication contract

Send request bodies as JSON with `Content-Type: application/json`. Responses
are JSON. Use the ID returned by the create request for later writes.

| Method | Path | JSON request body | Successful response |
|---|---|---|---|
| POST | /products | `{"name":"Desk lamp","price":"19.99","description":"LED task light"}` | 201 and saved record with unique ID |
| GET | /products | — | 200 and an array of records, or `[]` when empty |
| PATCH | /products/{id} | `{"price":"17.50"}` | 200 and updated product |

Invalid fields return HTTP 400 with an `error` field identifying the problem.
Prices must be nonnegative and are returned as strings with two decimal places. Unknown product IDs return 404.

## Request and receive data from Python

With the service running, this example creates a record and reads it back
from the list. Run it in a separate terminal or from your Main Program.

```python
import json
from urllib.request import Request, urlopen

url = "http://127.0.0.1:5007/products"
request = Request(
    url,
    data=json.dumps({'name': 'Desk lamp', 'price': '19.99', 'description': 'LED task light'}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urlopen(request, timeout=5) as response:
    created = json.load(response)

with urlopen(url, timeout=5) as response:
    records = json.load(response)

record = next(item for item in records if item["id"] == created["id"])
print(record)
```

## Request sequence

```mermaid
sequenceDiagram
    participant Client as Main Program
    participant API as Flask service
    participant DB as SQLite
    Client->>API: POST /products with JSON
    API->>API: Validate fields
    alt Valid fields
        API->>DB: Insert record and commit
        DB-->>API: Saved record ID
        API-->>Client: 201 with saved record
    else Invalid fields
        API-->>Client: 400 with error
    end
    Client->>API: GET /products
    API->>DB: Query saved records
    DB-->>API: Record list
    API-->>Client: 200 with JSON array
```
