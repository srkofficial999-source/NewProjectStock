import os, asyncio, aioredis, json
from broker import place_order_stub

REDIS = os.environ.get("REDIS_URL","redis://redis:6379/0")
redis = aioredis.from_url(REDIS, decode_responses=True)

async def run():
    while True:
        item = await redis.brpop("orders:to_execute", timeout=5)
        if item:
            _, raw = item
            order = json.loads(raw)
            try:
                resp = place_order_stub(order)
                await redis.lpush("orders:log", json.dumps({"action":"executed","order":order,"resp":resp}))
            except Exception as e:
                await redis.lpush("orders:log", json.dumps({"action":"error","order":order,"error":str(e)}))
        else:
            await asyncio.sleep(1)

if __name__=="__main__":
    asyncio.run(run())
