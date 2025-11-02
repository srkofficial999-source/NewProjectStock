from fastapi import FastAPI, Request, HTTPException
import aioredis, os, json
from datetime import datetime

REDIS = os.environ.get("REDIS_URL","redis://redis:6379/0")
ADMIN_API_KEY = os.environ.get("ADMIN_API_KEY","secret")
redis = aioredis.from_url(REDIS, decode_responses=True)
app = FastAPI()

@app.get("/health")
async def health(): return {"status":"ok"}

@app.get("/top_signals")
async def top_signals():
    raw = await redis.get("top_signals:latest")
    if not raw: return {"buys":[], "sells":[], "ts": None}
    return json.loads(raw)

@app.post("/execute_confirm")
async def execute_confirm(request: Request):
    token = request.headers.get("x-api-key")
    if token != ADMIN_API_KEY:
        raise HTTPException(status_code=401, detail="unauth")
    data = await request.json()
    if not all(k in data for k in ("signal_id","symbol","side","qty")):
        raise HTTPException(status_code=400, detail="bad payload")
    await redis.lpush("orders:to_execute", json.dumps(data))
    await redis.lpush("orders:log", json.dumps({"action":"queued","data":data,"ts":datetime.utcnow().isoformat()}))
    return {"status":"queued"}
