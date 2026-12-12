"""
بوت تليجرام لإشارات تداول الذهب (XAUUSD)
الاستراتيجية: تقاطع متوسطات متحركة (MA) + فلتر RSI
---------------------------------------------------------
تنبيه مهم: هاد البوت بيرسل إشارات بس (معلومات)، ما بينفذ صفقات فعلية.
التنفيذ يصير يدوياً منك بتطبيق MT5 على جوالك.
لا يوجد أي استراتيجية مضمونة الربح - التداول فيه مخاطرة حقيقية.
"""

import os
import time
import requests
from datetime import datetime

# ============ الإعدادات - عدّل هاي القيم ============
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "ضع_التوكن_هون")
TELEGRAM_CHAT_ID   = os.environ.get("TELEGRAM_CHAT_ID", "ضع_الشات_آيدي_هون")
TWELVEDATA_API_KEY = os.environ.get("TWELVEDATA_API_KEY", "ضع_مفتاح_API_هون")

SYMBOL          = "XAU/USD"
FAST_MA_PERIOD  = 20
SLOW_MA_PERIOD  = 50
RSI_PERIOD      = 14
RSI_OVERBOUGHT  = 70
RSI_OVERSOLD    = 30
CHECK_INTERVAL_SECONDS = 1800   # كل 30 دقيقة (عشان ما نستهلك حصة الـ API المجانية)
INTERVAL        = "1h"          # الفريم الزمني للشموع

# ============ دوال مساعدة ============

def send_telegram_message(text: str):
    """يرسل رسالة على تليجرام"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"}
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print(f"[{datetime.now()}] تم إرسال الرسالة بنجاح")
    except Exception as e:
        print(f"[{datetime.now()}] خطأ بإرسال الرسالة: {e}")


def fetch_price_data():
    """يجيب بيانات الشموع (أسعار) من TwelveData"""
    url = "https://api.twelvedata.com/time_series"
    params = {
        "symbol": SYMBOL,
        "interval": INTERVAL,
        "outputsize": SLOW_MA_PERIOD + 20,
        "apikey": TWELVEDATA_API_KEY,
    }
    try:
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        if "values" not in data:
            print(f"[{datetime.now()}] خطأ بجلب البيانات: {data}")
            return None
        # البيانات بترجع من الأحدث للأقدم، فنعكسها للترتيب الزمني الصح
        closes = [float(candle["close"]) for candle in reversed(data["values"])]
        return closes
    except Exception as e:
        print(f"[{datetime.now()}] خطأ بالاتصال بـ API: {e}")
        return None


def calculate_sma(prices, period):
    """يحسب المتوسط المتحرك البسيط لآخر period من الأسعار"""
    if len(prices) < period:
        return None
    return sum(prices[-period:]) / period


def calculate_rsi(prices, period=14):
    """يحسب مؤشر RSI"""
    if len(prices) < period + 1:
        return None

    gains, losses = [], []
    for i in range(1, len(prices)):
        change = prices[i] - prices[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))

    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period

    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


# ============ المنطق الأساسي ============

def check_for_signal():
    prices = fetch_price_data()
    if prices is None or len(prices) < SLOW_MA_PERIOD + 2:
        print(f"[{datetime.now()}] بيانات غير كافية، تخطي هالفحص")
        return

    # نحسب المتوسطات لآخر شمعتين عشان نكتشف التقاطع
    fast_ma_now  = calculate_sma(prices, FAST_MA_PERIOD)
    slow_ma_now  = calculate_sma(prices, SLOW_MA_PERIOD)
    fast_ma_prev = calculate_sma(prices[:-1], FAST_MA_PERIOD)
    slow_ma_prev = calculate_sma(prices[:-1], SLOW_MA_PERIOD)
    rsi_now      = calculate_rsi(prices, RSI_PERIOD)

    if None in (fast_ma_now, slow_ma_now, fast_ma_prev, slow_ma_prev, rsi_now):
        return

    current_price = prices[-1]
    cross_up   = fast_ma_prev <= slow_ma_prev and fast_ma_now > slow_ma_now
    cross_down = fast_ma_prev >= slow_ma_prev and fast_ma_now < slow_ma_now

    print(f"[{datetime.now()}] السعر: {current_price:.2f} | MA سريع: {fast_ma_now:.2f} "
          f"| MA بطيء: {slow_ma_now:.2f} | RSI: {rsi_now:.1f}")

    if cross_up and rsi_now < RSI_OVERBOUGHT:
        sl = current_price - (current_price * 0.005)   # تقريبي، يفضل تعديله حسب ATR الفعلي
        tp = current_price + (current_price * 0.01)
        message = (
            f"🟢 <b>إشارة شراء - XAUUSD</b>\n\n"
            f"💰 السعر الحالي: {current_price:.2f}\n"
            f"📊 RSI: {rsi_now:.1f}\n"
            f"🛑 وقف خسارة مقترح: {sl:.2f}\n"
            f"🎯 هدف مقترح: {tp:.2f}\n\n"
            f"⚠️ هاي إشارة للمراجعة فقط، القرار والتنفيذ إلك"
        )
        send_telegram_message(message)

    elif cross_down and rsi_now > RSI_OVERSOLD:
        sl = current_price + (current_price * 0.005)
        tp = current_price - (current_price * 0.01)
        message = (
            f"🔴 <b>إشارة بيع - XAUUSD</b>\n\n"
            f"💰 السعر الحالي: {current_price:.2f}\n"
            f"📊 RSI: {rsi_now:.1f}\n"
            f"🛑 وقف خسارة مقترح: {sl:.2f}\n"
            f"🎯 هدف مقترح: {tp:.2f}\n\n"
            f"⚠️ هاي إشارة للمراجعة فقط، القرار والتنفيذ إلك"
        )
        send_telegram_message(message)


def main():
    print("البوت اشتغل، بيراقب سعر الذهب...")
    send_telegram_message("✅ بوت إشارات الذهب اشتغل وعم يراقب السوق")
    while True:
        check_for_signal()
        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
