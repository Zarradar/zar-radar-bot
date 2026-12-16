
import os
import json
import urllib.request
from datetime import datetime, timezone, timedelta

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

    published_at = item.get("published_at")

    if not published_at:
        raise ValueError("Publication time unavailable")

    updated = datetime.fromisoformat(
        published_at.replace("Z", "+00:00")
    time_text = (
    item.get("published_at")
    or item.get("updated_at")
    or item.get("as_of")
)

if not time_text:
    raise ValueError("Publication time unavailable")

updated = datetime.fromisoformat(
    time_text.replace("Z", "+00:00")
)

if updated.tzinfo is None:
    updated = updated.replace(tzinfo=timezone.utc)

    if updated.tzinfo is None:
        updated = updated.replace(tzinfo=timezone.utc)

    return float(price), updated


def send_message(message):

    url = (
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    )

    data = json.dumps({
        "chat_id": CHANNEL_ID,
        "text": message,
        "disable_web_page_preview": True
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

    # محاسبه قیمت هر گرم طلای ۱۸ عیار
    gram_price = price / 4.3318

    formatted_gram = f"{gram_price:,.0f}"

    iran_time = updated.astimezone(
        timezone(timedelta(hours=3, minutes=30))
    )

    message = (
        "🛰 زر رادار\n\n"
        f"💰 مظنه آبشده: {formatted_price} تومان\n"
        f"🟡 هر گرم طلای ۱۸ عیار: {formatted_gram} تومان\n\n"
        f"🕒 آخرین به‌روزرسانی: "
        f"{iran_time.strftime('%Y/%m/%d - %H:%M:%S')}\n\n"
        "📡 منبع: نرخ‌آرا"
    )

    send_message(message)

    print("Zar Radar message sent successfully")


if __name__ == "__main__":
    main()
