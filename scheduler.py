import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from stock_finder import morning_job

sched = AsyncIOScheduler()

def start():
    sched.add_job(lambda: asyncio.create_task(morning_job()), 'cron', hour=3, minute=48)
    sched.add_job(lambda: asyncio.create_task(morning_job()), 'cron', hour=6, minute=30)
    sched.start()
    print("Scheduler started.")
    try:
        asyncio.get_event_loop().run_forever()
    except (KeyboardInterrupt, SystemExit):
        pass

if __name__=="__main__":
    start()
