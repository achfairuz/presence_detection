# interface/presence_controller.py
from datetime import datetime
from infrastructure.api_client import APIClient
import sys

class PresenceController:
    def __init__(self, device_id: str, base_url: str, presence_handler):
        self.device_id = device_id
        self.api_client = APIClient(base_url=f"{base_url}/presences")
        self.use_case = presence_handler

    def handle(self, present: bool):
        events, should_exit = self.use_case.execute(present)

        if not events:
            if should_exit:
                sys.exit("Program dihentikan otomatis (no event)")
            return None

        # pastikan events list
        if not isinstance(events, list):
            events = [events]

        print("PresenceController Event:", events)

        # siapkan data untuk API
        data = [
            {
                "device_id": self.device_id,
                "status": event.status,
                "timestamp": event.timestamp.isoformat()
                if hasattr(event, "timestamp")
                else datetime.now().isoformat(),
                "duration_seconds": event.duration_seconds,
            }
            for event in events
        ]

        try:
            response = self.api_client.send_event(data=data)
            print("API Response:", response["data"])
        except Exception as e:
            print("Gagal kirim ke API:", e)

        # 🚨 baru exit setelah kirim event
        if should_exit:
            last_event = events[-1]
            sys.exit(
                f"[{last_event.timestamp}] Event: {last_event}\n"
                f"Program dihentikan otomatis"
            )

        return events[-1]
