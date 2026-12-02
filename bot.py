import os
import json
import urllib.request
from datetime import datetime

API_KEY = os.environ["TALASANJ_API_KEY"]
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

url = "https://talasanj.info/api/v1/prices"

req = urllib.request.Request(
    url,
    headers={"Authorization": f"Bearer {API_KEY}"}
)

with urllib.request.urlopen(req, timeout=30) as response:
    data = json.loads(response.read().decode("utf-8"))

message = "📡 زر رادار | گزارش قیمت طلا\n\n"

def show_values(obj, prefix=""):
    global message
    if isinstance(obj, dict):
        for key, value in obj.items():
            show_values(value, f"{prefix}{key} ")
    elif isinstance(obj, list):
        for item in obj:
            show_values(item, prefix)
    else:
        message += f"🔹 {prefix}: {obj}\n"

show_values(data)

message += "\n⏰ زمان دریافت: " + datetime.now().strftime("%Y-%m-%d %H:%M")

send_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
payload = json.dumps({
    "chat_id": CHANNEL_ID,
    "text": message
}).encode("utf-8")

send_req = urllib.request.Request(
    send_url,
    data=payload,
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(send_req, timeout=30) as response:
    print(response.read().decode("utf-8"))
