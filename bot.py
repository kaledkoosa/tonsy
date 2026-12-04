import os
import time
import threading
import requests
from flask import Flask

# جلب التوكن ومعرّف القناة من إعدادات Render (Environment Variables)
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

COIN_ID = "the-open-network"  # العملة الأساسية لشبكة TON (Gram)
CURRENCY = "usd"
INTERVAL = 300                # 300 ثانية = 5 دقائق

app = Flask(__name__)

@app.route('/')
def home():
    return "GRAM (TON) Price Bot is Running!"

def get_crypto_price(coin, currency):
    # الرابط الكامل والصحيح لجلب السعر من CoinGecko
    url = f"https://coingecko.com{coin}&vs_currencies={currency}"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        return data[coin][currency]
    except Exception as e:
        print(f"خطأ في جلب السعر: {e}")
        return None

def send_telegram_message(message):
    if not BOT_TOKEN or not CHAT_ID:
        print("خطأ: لم يتم العثور على BOT_TOKEN أو CHAT_ID في متغيرات البيئة!")
        return

    # الرابط الكامل والصحيح لإرسال الرسائل عبر تيليجرام
    url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code != 200:
            print(f"فشل الإرسال لتيليجرام: {response.text}")
    except Exception as e:
        print(f"خطأ في الاتصال بتيليجرام: {e}")

def run_bot():
    print("تم تشغيل البوت بنجاح وجاري مراقبة السعر...")
    while True:
        price = get_crypto_price(COIN_ID, CURRENCY)
        if price is not None:
            msg = f"💎 *تحديث سعر GRAM (TON)*\nالسعر الحالي: *${price:.4f}*"
            send_telegram_message(msg)
            print(f"تم النشر في القناة: ${price:.4f}")
        time.sleep(INTERVAL)

if __name__ == "__main__":
    # تشغيل البوت في الخلفية
    threading.Thread(target=run_bot, daemon=True).start()
    
    # تشغيل خادم الويب المطلوب لاستضافة Render
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
