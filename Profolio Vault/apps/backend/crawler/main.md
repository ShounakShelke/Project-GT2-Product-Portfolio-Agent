# main.py

**Path:** `apps\backend\crawler\main.py`

## Imports
- `schedule`
- `time`
- `kg_manager`
- `crawler`
- `config`

## Classes

## Functions
- `run_daily_tasks`
- `run_weekly_tasks`
- `run_monthly_tasks`
- `main`

## Source Code
```python
import schedule
import time
from kg_manager import KGManager
from crawler import CVCrawler
import config


def run_daily_tasks():
    print("Running Daily Tasks...")
    kg = KGManager()
    crawler = CVCrawler(kg)
    crawler.run_incremental_crawl()
    kg.close()


def run_weekly_tasks():
    print("Running Weekly Tasks (e.g. Dealers, Pricing)...")
    # Extended logic goes here
    pass


def run_monthly_tasks():
    print("Running Monthly Tasks (e.g. Annual Reports)...")
    # Extended logic goes here
    pass


def main():
    print("Starting Autonomous CV Knowledge Graph System...")

    # Run once at startup
    run_daily_tasks()

    # Schedule tasks based on config
    schedule.every(config.SCHEDULE_DAILY).hours.do(run_daily_tasks)
    schedule.every(config.SCHEDULE_WEEKLY).hours.do(run_weekly_tasks)
    schedule.every(config.SCHEDULE_MONTHLY).hours.do(run_monthly_tasks)

    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    main()

```
