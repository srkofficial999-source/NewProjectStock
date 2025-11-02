import os, json, asyncio
import aiohttp, aioredis
from datetime import datetime

REDIS = os.environ.get("REDIS_URL","redis://redis:6379/0")
TELE_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
redis = aioredis.from_url(REDIS, decode_responses=True)
TG_BASE = f"https://api.telegram.org/bot{TELE_TOKEN}"

async def send_message(text):
    async with aiohttp.ClientSession() as s:
        await s.post(f"{TG_BASE}/sendMessage", json={"chat_id": CHAT_ID, "text": text, "parse_mode":"HTML"})

async def worker():
    while True:
        item = await redis.brpop("alerts:pending", timeout=5)
        if item:
            _, raw = item
            payload = json.loads(raw)
            ts = payload.get('ts')
            text = f"🔥 <b>Top Signals</b> ({ts})\n\n<b>BUY</b>:\n"
            for i,s in enumerate(payload.get('buys',[]),1):
                text += f"{i}. {s['symbol']} @ {s['price']:.2f} | RSI:{s['rsi']:.0f} | Conf:{s['confidence']*100:.0f}%\n"
            text += "\n<b>SELL</b>:\n"
            for i,s in enumerate(payload.get('sells',[]),1):
                text += f"{i}. {s['symbol']} @ {s['price']:.2f} | RSI:{s['rsi']:.0f} | Conf:{s['confidence']*100:.0f}%\n"
            await send_message(text)
        else:
            await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(worker())
