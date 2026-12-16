from unittest.mock import patch
from src.database import Database
from src.api import get_stock_price


def test_database_summary(tmp_path):
    db_file = tmp_path / "test.db"
    db = Database(str(db_file))
    db.add_transaction(123, "income", "Зарплата", 50000)
    db.add_transaction(123, "expense", "Продукты", 15000)

    summary = db.get_summary(123)
    assert summary["income"] == 50000
    assert summary["expense"] == 15000
    assert summary["balance"] == 35000


@patch("src.api.requests.get")
def test_get_stock_price(mock_get):
    mock_get.return_value.json.return_value = {
        "Global Quote": {"05. price": "195.50", "10. change percent": "1.25%"}
    }
    result = get_stock_price("AAPL", "demo_key")
    assert "AAPL" in result
    assert "$195.50" in result
