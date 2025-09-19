from domain.entities import PresentUser
from datetime import datetime

class DisappearedUseCase:
    def __init__(self, device_id: str):
        self.device_id = device_id
    
    def execute(self, duration_seconds: int = 1) -> PresentUser:
        return PresentUser(
            device_id=self.device_id,
            timestamp=datetime.now(),
            duration_seconds=duration_seconds,
            status="disappeared"
        )