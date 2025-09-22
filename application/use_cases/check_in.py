from domain.entities import PresentUser
from datetime import datetime

class CheckInUseCase:
    def __init__(self, device_id: str,  ):
        self.device_id = device_id
        
    
    def execute(self, duration_seconds: int = 0) -> PresentUser:
        now = datetime.now()
        return PresentUser(
            device_id= self.device_id,
            timestamp=now,
            duration_seconds=duration_seconds,
            status="check_in"
        )
