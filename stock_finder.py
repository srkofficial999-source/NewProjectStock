import os, json, time, math
import aioredis, asyncio
import numpy as np, pandas as pd
from datetime import datetime
from ml_model import predict_confidence
REDIS = os.environ.get("REDIS_URL","redis://redis:6379/0")
redis = aioredis.from_url(REDIS, decode_responses=True)

def fetch_recent_candles(symbol, n=60):
    ts = pd.date_range(end=datetime.utcnow(), periods=n, freq='T')
    price = np.cumsum(np.random.randn(n))*0.5 + 100
    vol = np.abs(np.random.randn(n))*1000 + 500
    df = pd.DataFrame({"close": price, "volume": vol}, index=ts)
    return df

def compute_indicators(df):
    df['ema5'] = df['close'].ewm(span=5).mean()
    df['ema20'] = df['close'].ewm(span=20).mean()
    delta = df['close'].diff()
    up = delta.clip(lower=0)
    down = -1*delta.clip(upper=0)
    roll_up = up.rolling(14).mean()
    roll_down = down.rolling(14).mean()
    rs = roll_up/ (roll_down + 1e-9)
    df['rsi'] = 100 - (100/(1+rs))
    df['vol_avg20'] = df['volume'].rolling(20).mean().fillna(df['volume'].mean())
    return df

async def scan_universe(universe):
    candidates = []
    for sym in universe:
        df = fetch_recent_candles(sym, n=60)
        df = compute_indicators(df)
        latest = df.iloc[-1]
        buy = (latest.rsi < 35 and latest.ema5 > latest.ema20 and latest.volume > 1.5*latest.vol_avg20)
        sell = (latest.rsi > 65 and latest.ema5 < latest.ema20 and latest.volume > 1.5*latest.vol_avg20)
        if buy or sell:
            signal = {
                "symbol": sym,
                "side": "BUY" if buy else "SELL",
                "price": float(latest.close),
                "rsi": float(latest.rsi),
                "vol": float(latest.volume),
                "vol_avg": float(latest.vol_avg20),
                "ema5": float(latest.ema5),
                "ema20": float(latest.ema20),
                "ts": datetime.utcnow().isoformat()
            }
            signal['confidence'] = float(predict_confidence(signal))
            candidates.append(signal)
    buys = sorted([c for c in candidates if c['side']=='BUY'], key=lambda x:-x['confidence'])[:5]
    sells = sorted([c for c in candidates if c['side']=='SELL'], key=lambda x:-x['confidence'])[:5]
    payload = {"buys": buys, "sells": sells, "ts": datetime.utcnow().isoformat()}
    await redis.set("top_signals:latest", json.dumps(payload))
    await redis.lpush("alerts:pending", json.dumps(payload))
    return payload

async def morning_job():
    universe = ["RELIANCE","HDFCBANK","INFY","TCS","ICICIBANK","SBIN","LT","AXISBANK","KOTAKBANK","ONGC","GODREJ"]
    result = await scan_universe(universe)
    print("Morning scan done:", result['ts'])

if __name__ == "__main__":
    asyncio.run(morning_job())
