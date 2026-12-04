"""Store and update products of interest."""

from pathlib import Path

from common import create_service, database, format_cents, money_cents, request_body, required_text

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    description TEXT NOT NULL
);
"""


def product_details(row):
    product = dict(row)
    product["price"] = format_cents(product.pop("price_cents"))
    return product


def create_app(database_path=Path(__file__).with_name("products.sqlite3")):
    app = create_service(__name__, database_path, SCHEMA)

    @app.post("/products")
    def add_product():
        body = request_body()
        name = required_text(body, "name")
        price = money_cents(body, "price")
        description = required_text(body, "description")
        with database(database_path, write=True) as connection:
            cursor = connection.execute(
                "INSERT INTO products (name, price_cents, description) VALUES (?, ?, ?)",
                (name, price, description),
            )
            product_id = cursor.lastrowid
        return {"id": product_id, "name": name, "price": format_cents(price),
                "description": description}, 201

    @app.get("/products")
    def list_products():
        with database(database_path) as connection:
            rows = connection.execute("SELECT * FROM products ORDER BY id").fetchall()
        return [product_details(row) for row in rows]

    @app.patch("/products/<int:product_id>")
    def update_price(product_id):
        price = money_cents(request_body(), "price")
        with database(database_path, write=True) as connection:
            cursor = connection.execute(
                "UPDATE products SET price_cents = ? WHERE id = ?", (price, product_id)
            )
            if cursor.rowcount == 0:
                return {"error": "Product not found"}, 404
            row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        return product_details(row)

    return app


if __name__ == "__main__":
    create_app().run(port=5007)
