# app/core/config.py

import os
from dotenv import load_dotenv

# load dari file .env
load_dotenv()

class Config:
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
    DEVICE_ID = os.getenv("DEVICE_ID",)
    ABSENT_TIMEOUT = int(os.getenv("ABSENT_TIMEOUT", 12))
    AUTO_CHECKOUT_TIME = os.getenv("AUTO_CHECKOUT_TIME", "12:00")
    CHECKIN_TIME = os.getenv("CHECKIN_TIME", "08:00")
    DISAPPEARED_TIMEOUT = int(os.getenv("DISAPPEARED_TIMEOUT", 12))
    WEEKEND_DAYS = list(map(int, os.getenv("WEEKEND_DAYS", "5,6").split(",")))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 10))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
