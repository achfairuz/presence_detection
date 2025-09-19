from dataclasses import dataclass
from datetime import datetime

@dataclass
class PresentUser:
    device_id: str
    timestamp: datetime
    duration_seconds: int
    status: str