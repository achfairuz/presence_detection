from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

class SchedulerAdapter:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
    
    def add_job(self, func, hour: int, minute: int = 0):
        self.scheduler.add_job(func, "cron", hour=hour, minute=minute)

    def start(self):
        self.scheduler.start()

    def shutdown(self):
        self.scheduler.shutdown()