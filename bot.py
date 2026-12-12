import os
import json
import urllib.request

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

PRICE_URL = "https://raw.githubusercontent.com/hidevs/tabloo/main/data/latest-toman.json"

def get_prices():
    req = urllib.request.Request(
        PRICE_URL,
        headers={"User-Agent": "ZarRadarBot"}
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    items = []
    for group in payload["data"]["categories"].values():
        items.extend(group)

    prices = {}
    for item in items:
        if item["symbol"] in ("GOLD_18K_IRR", "GOLD_MESGHAL_IRR"):
            if item.get("stale") or item.get("price") is None:
                raise ValueError("Price data is stale or unavailable")
            prices[item["symbol"]] = item["price"]

    return prices, payload["data"]["generated_at_jalali"]

prices, updated = get_prices()

if len(prices) != 2:
    raise ValueError("Required prices not found")

message = (
    "📡 زر رادار\n"
    "━━━━━━━━━━━━━━\n"
    f"مثقال طلا: {prices['GOLD_MESGHAL_IRR']:,} تومان\n"
    f"طلای ۱۸ عیار: {prices['GOLD_18K_IRR']:,} تومان\n"
    "━━━━━━━━━━━━━━\n"
    f"زمان به‌روزرسانی منبع: {updated}\n"
    "منبع: Tabloo"
)

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

data = json.dumps({
    "chat_id": CHANNEL_ID,
    "text": message
}, ensure_ascii=False).encode("utf-8")

req = urllib.request.Request(
    url,
    data=data,
    headers={"Content-Type": "application/json; charset=utf-8"}
)

with urllib.request.urlopen(req, timeout=30) as response:
    print(response.read().decode("utf-8"))
