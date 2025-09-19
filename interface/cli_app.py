import time
from datetime import datetime
from infrastructure.camera_service import OpenCVCameraService
from infrastructure.scheduler_adapter import SchedulerAdapter
from application.use_cases.check_in import CheckInUseCase
from application.use_cases.check_out import checkOutUseCase
from application.use_cases.disappeared import DisappearedUseCase
from application.use_cases.handle_presence import HandlePresenceUseCase

DEVICE_ID = "1"

def main():
    camera = OpenCVCameraService()
    checkin_uc = CheckInUseCase(DEVICE_ID)
    checkout_uc = checkOutUseCase(DEVICE_ID)
    disappeared_uc = DisappearedUseCase(DEVICE_ID)
    presence_handler = HandlePresenceUseCase(
        DEVICE_ID,
        checkin_uc=checkin_uc,
        checkout_uc=checkout_uc,
        disappeared_uc=disappeared_uc,
        timeout=12
    )

    scheduler = SchedulerAdapter()
    scheduler.add_job(lambda: print("Auto CheckIn:", checkin_uc.execute(datetime.now())), 6, 0)
    scheduler.add_job(lambda: print("Auto CheckOut:", checkout_uc.execute(datetime.now())), 16, 0)
    scheduler.start()

    try:
        while True:
            present, _ = camera.detect_presence()
            event = presence_handler.execute(present)

            if event:   # hanya print kalau ada event nyata
                print(f"[{datetime.now()}] Event: {event}")

            time.sleep(1)

    except KeyboardInterrupt:
        camera.release()
        scheduler.shutdown()
        print("Stopped.")


if __name__ == "__main__":
    main()
