import sqlite3
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

DB_PATH = Path(__file__).with_name("orders.db")

STATUSES = (
    "Pending",
    "Processing",
    "Shipped",
    "Delivered",
    "Cancelled"
)


def to_cents(value):
    amount = Decimal(str(value))
    if amount < 0:
        raise ValueError("Price cannot be negative")
    return int((amount * 100).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    ))


class OrderDatabase:
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        self.create_table()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_table(self):
        with self.connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_no TEXT NOT NULL UNIQUE,
                    customer TEXT NOT NULL,
                    product TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    unit_price_cents INTEGER NOT NULL
                        CHECK(unit_price_cents >= 0),
                    status TEXT NOT NULL DEFAULT 'Pending',
                    order_date TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE INDEX IF NOT EXISTS idx_order_date
                ON orders(order_date)
            """)

    def add_order(self, order_no, customer, product,
                  quantity, unit_price, status="Pending",
                  order_date=None):

        order_no = str(order_no).strip()
        customer = str(customer).strip()
        product = str(product).strip()
        quantity = int(quantity)

        if not order_no or not customer or not product:
            raise ValueError("Order number, customer and product are required")

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        if status not in STATUSES:
            raise ValueError("Invalid order status")

        order_date = order_date or date.today().isoformat()
        date.fromisoformat(order_date)
        price_cents = to_cents(unit_price)

        with self.connect() as db:
            cursor = db.execute("""
                INSERT INTO orders
                (order_no, customer, product, quantity,
                 unit_price_cents, status, order_date, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                order_no, customer, product, quantity,
                price_cents, status, order_date,
                datetime.now().isoformat(timespec="seconds")
            ))
            return cursor.lastrowid

    def get_orders(self, search=""):
        search = f"%{search.strip()}%"
        with self.connect() as db:
            rows = db.execute("""
                SELECT * FROM orders
                WHERE order_no LIKE ?
                   OR customer LIKE ?
                   OR product LIKE ?
                ORDER BY id DESC
            """, (search, search, search)).fetchall()

        return [dict(row) for row in rows]

    def get_order(self, order_id):
        with self.connect() as db:
            row = db.execute(
                "SELECT * FROM orders WHERE id = ?",
                (order_id,)
            ).fetchone()
        return dict(row) if row else None

    def update_order(self, order_id, **changes):
        allowed = {
            "order_no", "customer", "product",
            "quantity", "unit_price", "status", "order_date"
        }

        if not changes or not set(changes).issubset(allowed):
            raise ValueError("Invalid update fields")

        order = self.get_order(order_id)
        if not order:
            raise ValueError("Order not found")

        values = {
            "order_no": order["order_no"],
            "customer": order["customer"],
            "product": order["product"],
            "quantity": order["quantity"],
            "unit_price": order["unit_price_cents"] / 100,
            "status": order["status"],
            "order_date": order["order_date"]
        }
        values.update(changes)

        if not str(values["order_no"]).strip():
            raise ValueError("Order number is required")
        if not str(values["customer"]).strip():
            raise ValueError("Customer is required")
        if not str(values["product"]).strip():
            raise ValueError("Product is required")
        if int(values["quantity"]) <= 0:
            raise ValueError("Quantity must be greater than zero")
        if values["status"] not in STATUSES:
            raise ValueError("Invalid order status")

        date.fromisoformat(values["order_date"])
        price_cents = to_cents(values["unit_price"])

        with self.connect() as db:
            db.execute("""
                UPDATE orders SET
                    order_no = ?, customer = ?, product = ?,
                    quantity = ?, unit_price_cents = ?,
                    status = ?, order_date = ?
                WHERE id = ?
            """, (
                str(values["order_no"]).strip(),
                str(values["customer"]).strip(),
                str(values["product"]).strip(),
                int(values["quantity"]),
                price_cents,
                values["status"],
                values["order_date"],
                order_id
            ))

    def delete_order(self, order_id):
        with self.connect() as db:
            cursor = db.execute(
                "DELETE FROM orders WHERE id = ?",
                (order_id,)
            )
            return cursor.rowcount > 0

    def sales_summary(self, period="day", target=None):
        if period not in ("day", "month"):
            raise ValueError("Period must be day or month")

        target = target or (
            date.today().isoformat()
            if period == "day"
            else date.today().strftime("%Y-%m")
        )

        if period == "day":
            date.fromisoformat(target)
            condition = "order_date = ?"
        else:
            datetime.strptime(target, "%Y-%m")
            condition = "substr(order_date, 1, 7) = ?"

        with self.connect() as db:
            row = db.execute(f"""
                SELECT
                    COUNT(*) AS order_count,
                    COALESCE(SUM(quantity), 0) AS items_sold,
                    COALESCE(SUM(quantity * unit_price_cents), 0)
                        AS revenue_cents
                FROM orders
                WHERE status = 'Delivered'
                  AND {condition}
            """, (target,)).fetchone()

        return {
            "order_count": row["order_count"],
            "items_sold": row["items_sold"],
            "revenue": row["revenue_cents"] / 100
        }


if __name__ == "__main__":
    database = OrderDatabase()
    print("Order database initialized successfully.")
    print("Database:", DB_PATH)
    print("SQLite engine ready.")
