import requests


def get_stock_price(symbol: str, api_key: str) -> str:
    url = "https://alphavantage.co" + "/query"
    params = {
        "function": "GLOBAL_QUOTE",
        "symbol": symbol.upper(),
        "apikey": api_key,
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        quote = data.get("Global Quote", {})
        if not quote or "05. price" not in quote:
            return f"Не удалось найти данные по тикеру {symbol.upper()}."
        price = float(quote["05. price"])
        change = quote.get("10. change percent", "0%")
        return f"Тикер: {symbol.upper()}\nТекущая цена: ${price:.2f}\nИзменение за день: {change}"
    except Exception as e:
        return f"Ошибка при запросе к API: {e}"
