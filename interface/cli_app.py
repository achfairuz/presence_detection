import time
from datetime import datetime
from infrastructure.camera_service import OpenCVCameraService
from infrastructure.scheduler_adapter import SchedulerAdapter
from interface.presence_controller import PresenceController
from application.use_cases.handle_presence import HandlePresenceUseCase
from application.use_cases.check_in import CheckInUseCase
from application.use_cases.check_out import checkOutUseCase
from application.use_cases.disappeared import DisappearedUseCase
from application.core.config import Config


DEVICE_ID = Config.DEVICE_ID
BASE_URL = Config.API_BASE_URL
ABSENT_TIMEOUT = Config.ABSENT_TIMEOUT
AUTO_CHECKOUT_TIME = Config.AUTO_CHECKOUT_TIME
CHECKIN_TIME = Config.CHECKIN_TIME
DISAPPEARED_TIMEOUT = Config.DISAPPEARED_TIMEOUT
WEEKEND_DAYS = Config.WEEKEND_DAYS

def main():
    check_in = CheckInUseCase(device_id=DEVICE_ID)
    check_out = checkOutUseCase(device_id=DEVICE_ID)
    disappeared = DisappearedUseCase(device_id=DEVICE_ID)
    presence_handle = HandlePresenceUseCase(
        device_id=DEVICE_ID,
        checkin_uc=check_in,
        checkout_uc=check_out,
        disappeared_uc=disappeared,
        timeout=ABSENT_TIMEOUT,
        waktu_checkout=AUTO_CHECKOUT_TIME,
        waktu_checkin=CHECKIN_TIME,
        disappeared_timeout=DISAPPEARED_TIMEOUT,
        weekend_days=WEEKEND_DAYS
        )
    camera = OpenCVCameraService()
    controller = PresenceController(
        device_id=DEVICE_ID,
        base_url=f"{BASE_URL}/api",
       presence_handler=presence_handle
    )

    scheduler = SchedulerAdapter()
    scheduler.add_job(lambda: controller.auto_checkin(), 6, 0)
    scheduler.add_job(lambda: controller.auto_checkout(), 16, 0)
    scheduler.start()

    try:
        while True:
            present, _ = camera.detect_presence()
            controller.handle(present)   # controller yang ngatur handle_presence
            time.sleep(1)

    except KeyboardInterrupt:
        camera.release()
        scheduler.shutdown()
        print("Stopped.")

if __name__ == "__main__":
    main()
