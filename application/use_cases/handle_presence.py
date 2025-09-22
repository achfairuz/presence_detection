from datetime import datetime
from typing import List

class HandlePresenceUseCase:
    """
    Use case untuk menangani kehadiran user berdasarkan status presence.
    - check-in
    - disappeared (hilang sementara)
    - checkout (manual, auto, atau karena timeout)
    """

    def __init__(
        self, 
        device_id: str, 
        checkin_uc, 
        checkout_uc, 
        disappeared_uc, 
        timeout: int, 
        waktu_checkout: str, 
        waktu_checkin: str, 
        disappeared_timeout: int,
        weekend_days = List[int]
    ):
        self.device_id = device_id
        self.checkin_uc = checkin_uc
        self.checkout_uc = checkout_uc
        self.disappeared_uc = disappeared_uc

        # State
        self.is_present = False          # status terakhir (True = hadir, False = tidak hadir)
        self.absent_since = None         # kapan mulai menghilang

        # Config
        self.timeout = timeout                   # batas waktu sebelum dianggap checkout
        self.waktu_checkout = waktu_checkout     # jam auto checkout
        self.waktu_checkin = waktu_checkin       # jam checkin default
        self.disappeared_timeout = disappeared_timeout  # ambang waktu hilang
        self.weekend_days = weekend_days         # hari libur (0=Senin, 6=Minggu)

    def execute(self, present: bool):
        now = datetime.now()

        # Case 5: Auto checkout pada jam tertentu
        if self._is_auto_checkout_time(now):
            return self._handle_auto_checkout(now)

        # Case 1: Check-in pertama kali
        if present and not self.is_present and not self.absent_since:
            return self._handle_first_checkin(now)

        # Case 2: User kembali hadir setelah hilang
        if present and not self.is_present and self.absent_since:
            return self._handle_reappear(now)

        # Case 3: User baru saja hilang cuma print "mulai hitung absen"
        if not present and self.is_present:
            return self._handle_start_absent(now)

        # Case 4: User tetap hilang dan melewati batas timeout
        if not present and not self.is_present and self.absent_since:
            return self._handle_absent_timeout(now)

        # Default: tidak ada event
        return None, False

    # -------------------------
    # Helper Methods per Case
    # -------------------------

    def _is_auto_checkout_time(self, now: datetime) -> bool:
        return now.strftime("%H:%M") == self.waktu_checkout

    def _handle_auto_checkout(self, now: datetime): #auto checkout pada jam tertentu
        duration = int((now - self.absent_since).total_seconds())
        if self.absent_since and not self.is_present and duration > self.disappeared_timeout:
            print(f"Auto checkout dengan disappeared, durasi: {duration} detik")
            disappeared_event = self.disappeared_uc.execute(duration_seconds=duration)
            checkout_event = self.checkout_uc.execute()
            self.absent_since = None
            return [disappeared_event, checkout_event], True

        print("Auto checkout tanpa disappeared...")
        return self.checkout_uc.execute(), True

    def _handle_first_checkin(self, now: datetime):
        # Cek apakah hari ini hari libur
        if now.weekday() in self.weekend_days:
            print("Hari ini hari libur, tidak perlu check-in.")
            self.is_present = True
            self.absent_since = None
            return None, True
        
        # Cek jika lebih dari jam checkout
        checkin_hour, checkin_minute = map(int, self.waktu_checkout.split(":"))
        if now.hour > checkin_hour or (now.hour == checkin_hour and now.minute > checkin_minute):
            print("Sudah lewat jam checkout, tidak perlu check-in.")
            self.is_present = True
            self.absent_since = None
            return None, True
        
        checkin_hour, checkin_minute = map(int, self.waktu_checkin.split(":"))
        scheduled_checkin = now.replace(
            hour=checkin_hour, minute=checkin_minute, second=0, microsecond=0
        )
        now_trimmed = now.replace(second=0, microsecond=0)

        duration = 0
        if now_trimmed > scheduled_checkin:
            duration = int((now_trimmed - scheduled_checkin).total_seconds())
            print(f"Telat check-in: {duration} detik")

        self.is_present = True
        self.absent_since = None
        return self.checkin_uc.execute(duration_seconds=duration), False

    def _handle_reappear(self, now: datetime):
        duration = int((now - self.absent_since).total_seconds())
        self.is_present = True
        self.absent_since = None

        if duration > self.disappeared_timeout:
            print(f"User kembali setelah hilang: {duration} detik (disappeared event)")
            return self.disappeared_uc.execute(duration_seconds=duration), False

        print(f"User kembali setelah hilang singkat: {duration} detik (tidak dihitung)")
        return None, False

    def _handle_start_absent(self, now: datetime): # user baru enghilang
        print("Mulai hitung absen...")
        self.is_present = False
        self.absent_since = now
        return None, False

    def _handle_absent_timeout(self, now: datetime):  # user tetap hilang dan melewati batas timeout
        duration = int((now - self.absent_since).total_seconds())
        if duration > self.timeout:
            print(f"Timeout absen tercapai: {duration} detik (batas {self.timeout} detik)")

            self.absent_since = None
            self.is_present = False  # pastikan state konsisten

            event_disappeared = self.disappeared_uc.execute(duration_seconds=duration)
            event_checkout = self.checkout_uc.execute()

            return [event_disappeared, event_checkout], True

        return [], False  # ⬅️ ganti None jadi list kosong biar konsisten
