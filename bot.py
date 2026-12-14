import os
import json
import urllib.request
from datetime import datetime, timezone

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

PRICE_URL = (
    "https://nerkhara.com/api/v1/latest/gold-mesghal.json"
)


def get_price():
    req = urllib.request.Request(
        PRICE_URL,
        headers={"User-Agent": "ZarRadarBot"}
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    item = payload["item"]

    if item.get("stale") is True:
        raise ValueError("Gold price is outdated")

    if item.get("unit") != "IRT":
        raise ValueError("Unexpected price unit")

    price = item.get("price")

    if price is None or float(price) <= 0:
        raise ValueError("Gold price unavailable")

    updated = datetime.fromisoformat(
        item["updated_utc"].replace("Z", "+00:00")
    )

    if updated.tzinfo is None:
        updated = updated.replace(tzinfo=timezone.utc)

    age = datetime.now(timezone.utc) - updated

    if age > __import__("datetime").timedelta(minutes=30):
        raise ValueError("Price is too old")

    return float(price), updated


def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = json.dumps({
        "chat_id": CHANNEL_ID,
        "text": message
    }, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json; charset=utf-8"
        }
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result.get("ok"):
        raise ValueError("Telegram message failed")


def main():
    price, updated = get_price()

    formatted_price = f"{price:,.0f}"

    message = (
        "🟡 زر رادار\n"
        "━━━━━━━━━━━━━━\n"
        f"💰آبشدی هر مثقال: {formatted_price} تومان\n"
        "━━━━━━━━━━━━━━\n"
        f"🕒 زمان آخرین به‌روزرسانی: "
        f"{updated.strftime('%Y-%m-%d %H:%M')} UTC\n"
        "📡 منبع: NerkhAra\n"
        "https://nerkhara.com/"
    )

    send_message(message)

    print("Zar Radar message sent successfully")


if __name__ == "__main__":
    main()
