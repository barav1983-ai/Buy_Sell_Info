import websocket
import json
import pandas as pd
import datetime

SYMBOL = "ethusdt"
WINDOW_SEC = 10  # усреднение по времени

buy_vol = 0
sell_vol = 0
last_reset = None
rows = []

def on_message(ws, message):
    global buy_vol, sell_vol, last_reset, rows
    data = json.loads(message)
    qty = float(data['q'])
    is_sell = data['m']  # true = агрессивный продавец

    if is_sell:
        sell_vol += qty
    else:
        buy_vol += qty

    timestamp = datetime.datetime.utcfromtimestamp(data['T']/1000)

    if last_reset is None:
        last_reset = timestamp

    # Каждые WINDOW_SEC секунд сохраняем в CSV
    if (timestamp - last_reset).total_seconds() >= WINDOW_SEC:
        rows.append({"timestamp": timestamp, "buy": buy_vol, "sell": sell_vol})
        df = pd.DataFrame(rows)
        df.to_csv("cvd_simple.csv", index=False)
        print(f"{timestamp} | Buy: {buy_vol:.4f} | Sell: {sell_vol:.4f}")
        buy_vol = 0
        sell_vol = 0
        last_reset = timestamp

def on_open(ws):
    print(f"✅ Connected to {SYMBOL} stream")

def on_close(ws, *_):
    print("❌ WebSocket closed")

ws_url = f"wss://fstream.binance.com/ws/{SYMBOL}@aggTrade"
ws = websocket.WebSocketApp(ws_url, on_message=on_message, on_open=on_open, on_close=on_close)
ws.run_forever()
