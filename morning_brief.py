import os
import feedparser
import requests
import yfinance as yf

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

# 1. Fetch Previous Close & Change for NIFTY 50 & SENSEX
indices = {"NIFTY 50": "^NSEI", "SENSEX": "^BSESN"}
index_lines = []

for name, symbol in indices.items():
    data = yf.Ticker(symbol).history(period="2d")
    if len(data) >= 2:
        prev_close = round(float(data["Close"].iloc[-2]), 2)
        last_close = round(float(data["Close"].iloc[-1]), 2)
        change_pct = round(((last_close - prev_close) / prev_close) * 100, 2)
        emoji = "🟢" if change_pct >= 0 else "🔴"
        index_lines.append(f"{emoji} *{name}:* {last_close:,.2f} ({change_pct:+}%)")

# 2. Fetch Top 5 Live Indian Market Headlines
RSS_URL = "https://indiatimes.com/markets/rssfeeds/1977021501.cms"
feed = feedparser.parse(RSS_URL)
headlines = [f"• {entry.title}" for entry in feed.entries[:5]]

# 3. Format & Send to Telegram
message = (
    "☀️ *MORNING NSE MARKET BRIEF* 🇮🇳\n\n"
    "*Benchmark Snapshot:*\n" + "\n".join(index_lines) + "\n\n"
    "*Top Market Headlines:*\n" + "\n".join(headlines) + "\n\n"
    "📊 *Explore Live NSE Charts, RSI Screener & SIP Tools:*\n"
    "https://streamlit.app"
)


url = "https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
res = requests.post(url, json={"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"})
print("Status:", res.status_code)
