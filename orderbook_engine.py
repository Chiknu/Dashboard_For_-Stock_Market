"""
Order Book Analysis (Crypto only — KuCoin ke through)
Batata hai sabse bada Buy Wall aur Sell Wall kaha lage hue hain
(matlab kis price pe sabse zyada buy/sell orders queue mein hain).

NOTE: Forex/Gold (yfinance) ke liye ye kaam nahi karta — yfinance
L2 order book data nahi deta, sirf OHLCV deta hai. Isliye ye feature
sirf Crypto pairs ke liye available hai.
"""

import pandas as pd


def fetch_order_book(exchange, symbol: str, limit: int = 50) -> dict:
    """
    exchange: ccxt exchange object (KuCoin)
    Returns {"bids": [[price, qty], ...], "asks": [[price, qty], ...]}
    bids = buy orders (log qty ke sath), asks = sell orders
    """
    try:
        ob = exchange.fetch_order_book(symbol, limit=limit)
        return {"bids": ob.get("bids", []), "asks": ob.get("asks", [])}
    except Exception as e:
        print(f"[ERROR] order book fetch failed for {symbol}: {e}")
        return {"bids": [], "asks": []}


def find_largest_wall(orders: list) -> dict:
    """
    orders: [[price, qty], ...]
    Sabse zyada quantity wale price level ko "wall" kehte hain — ye woh price hai
    jaha sabse zyada buy ya sell orders queue mein khade hain.
    """
    if not orders:
        return {"price": None, "qty": None}

    largest = max(orders, key=lambda x: x[1])
    return {"price": largest[0], "qty": largest[1]}


def build_order_book_summary(exchange, symbol: str, limit: int = 50) -> dict:
    """
    Ek pair ke liye poora order book summary — biggest buy wall, biggest sell wall,
    aur depth data (chart banane ke liye).
    """
    ob = fetch_order_book(exchange, symbol, limit)
    bids = ob["bids"]
    asks = ob["asks"]

    buy_wall = find_largest_wall(bids)
    sell_wall = find_largest_wall(asks)

    bid_df = pd.DataFrame(bids, columns=["price", "qty"]) if bids else pd.DataFrame(columns=["price", "qty"])
    ask_df = pd.DataFrame(asks, columns=["price", "qty"]) if asks else pd.DataFrame(columns=["price", "qty"])

    total_bid_qty = bid_df["qty"].sum() if not bid_df.empty else 0
    total_ask_qty = ask_df["qty"].sum() if not ask_df.empty else 0

    if total_bid_qty + total_ask_qty > 0:
        pressure = "Buy Pressure Zyada" if total_bid_qty > total_ask_qty else "Sell Pressure Zyada"
    else:
        pressure = "No Data"

    return {
        "buy_wall": buy_wall,
        "sell_wall": sell_wall,
        "bid_df": bid_df,
        "ask_df": ask_df,
        "total_bid_qty": round(total_bid_qty, 4),
        "total_ask_qty": round(total_ask_qty, 4),
        "pressure": pressure,
    }
