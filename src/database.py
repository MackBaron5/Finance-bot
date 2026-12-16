import sqlite3
from datetime import datetime, timedelta


class Database:
    def __init__(self, db_path: str = "finance.db"):
        self.db_path = db_path
        self._create_table()

    def _create_table(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    t_type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def add_transaction(self, user_id: int, t_type: str, category: str, amount: float):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO transactions (user_id, t_type, category, amount, created_at) VALUES (?, ?, ?, ?, ?)",
                (user_id, t_type, category, amount, now),
            )

    def get_summary(self, user_id: int, days: int = 30) -> dict:
        since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT t_type, SUM(amount) FROM transactions WHERE user_id = ? AND created_at >= ? GROUP BY t_type",
                (user_id, since),
            )
            data = dict(cursor.fetchall())
        income = data.get("income", 0.0)
        expense = data.get("expense", 0.0)
        return {"income": income, "expense": expense, "balance": income - expense}
