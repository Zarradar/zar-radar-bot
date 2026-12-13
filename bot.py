import os
import json
import urllib.request
from datetime import datetime, timezone, timedelta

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

    # Check update time
    generated_at = datetime.fromisoformat(
        payload["data"]["generated_at"].replace("Z", "+00:00")
    )

    age = datetime.now(timezone.utc) - generated_at

    if age > timedelta(minutes=30) or age < timedelta(minutes=-5):
        raise ValueError("Price data is not up to date")

    # Read gold prices
    items = []

    for group in payload["data"]["categories"].values():
        items.extend(group)

    prices = {}

    for item in items:
        symbol = item.get("symbol")

        if symbol in ("GOLD_18K_IRR", "GOLD_MESGHAL_IRR"):
            if item.get("stale") or item.get("price") is None:
                raise ValueError("Gold price is stale or unavailable")

            prices[symbol] = item["price"]

    if len(prices) != 2:
        raise ValueError("Required gold prices not found")

    return prices, payload["data"]["generated_at_jalali"]


# Get prices
prices, updated = get_prices()

# Create Telegram message
message = (
    "📡 زر رادار\n"
    "━━━━━━━━━━━━━━\n"
    f"مظنه طلا (مثقال): {prices['GOLD_MESGHAL_IRR']:,.0f} تومان\n"
    f"طلای ۱۸ عیار: {prices['GOLD_18K_IRR']:,.0f} تومان\n"
    "━━━━━━━━━━━━━━\n"
    f"زمان به‌روزرسانی منبع: {updated}\n"
    "منبع: Tabloo"
)

# Send to Telegram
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
    result = json.loads(response.read().decode("utf-8"))

    if not result.get("ok"):
        raise ValueError("Telegram message failed")

    print("Zar Radar message sent successfully")
