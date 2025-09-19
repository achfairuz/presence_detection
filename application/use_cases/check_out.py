from domain.entities import PresentUser
from datetime import datetime

class checkOutUseCase:
    def __init__(self, device_id: str):
        self.device_id = device_id
    
    def execute(self) -> PresentUser:
        return PresentUser(
            device_id=self.device_id,
            timestamp=datetime.now(),
            duration_seconds=0,
            status="check_out"
        )
        
    