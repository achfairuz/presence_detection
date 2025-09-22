# app/core/utils.py

from datetime import datetime
import logging

def get_current_time_str() -> str:
    """Return waktu sekarang dalam format string yang rapi"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def setup_logger(name: str, level="INFO"):
    """Setup logger sederhana"""
    logger = logging.getLogger(name)
    handler = logging.StreamHandler()
    formatter = logging.Formatter('[%(asctime)s] %(levelname)s: %(message)s')
    handler.setFormatter(formatter)
    if not logger.handlers:
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger

def parse_duration(seconds: int) -> str:
    """Convert detik jadi format menit:detik"""
    minutes, sec = divmod(seconds, 60)
    return f"{minutes}m {sec}s"
