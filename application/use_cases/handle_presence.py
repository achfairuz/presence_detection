from datetime import datetime, time
import sys

class HandlePresenceUseCase:
    def __init__(self, device_id: str, checkin_uc, checkout_uc, disappeared_uc, timeout: int = 12):
        self.device_id = device_id
        self.checkin_uc = checkin_uc
        self.checkout_uc = checkout_uc
        self.disappeared_uc = disappeared_uc
        self.last_presence = False          # status terakhir (True = hadir, False = tidak hadir)
        self.last_seen_time = None          # kapan terakhir terlihat
        self.absent_start = None            # kapan mulai menghilang
        self.waktu_checkout = time(16,0)
        self.timeout = timeout              # batas waktu sebelum dianggap checkout

    def execute(self, present: bool):
        now = datetime.now()

        # Case 1: User baru muncul (check-in pertama kali)
        if present and not self.last_presence and not self.absent_start:
            self.last_presence = True
            self.last_seen_time = now
            self.absent_start = None  # reset absen
            return self.checkin_uc.execute()

        # Case 2: User kembali hadir setelah sempat hilang (disappeared → hadir lagi)
        elif present and not self.last_presence and self.absent_start:
            duration = (now - self.absent_start).total_seconds()
            self.last_presence = True
            self.last_seen_time = now
            self.absent_start = None  # reset absen
            return self.disappeared_uc.execute(duration_seconds=int(duration))

        # Case 3: User baru saja hilang (mulai hitung absen)
        elif not present and self.last_presence:
            print("Mulai hitung absen...")
            self.last_presence = False
            self.absent_start = now   # catat awal hilang
            return None  # belum dianggap disappeared, tunggu apakah muncul lagi

        # Case 4: User tetap hilang, cek apakah sudah timeout → Checkout
        elif not present and not self.last_presence and self.absent_start:
            duration = (now - self.absent_start).total_seconds()
            if duration > self.timeout:
                self.absent_start = None  # reset absen karena sudah checkout
                event = self.checkout_uc.execute()
                sys.exit(
                    f"[{datetime.now()}] Event: {event}\n"
                    f"Program dihentikan karena user sudah menghilang selama {int(duration)} detik dan dihitung otomatis checkout."
                )
        elif present and self.last_presence and self.waktu_checkout == now.time():
            event = self.checkout_uc.execute()
            sys.exit(
                f"[{datetime.now()}] Event: {event}\n"
                f"Program dihentikan karena sudah jam 16:00 dan dihitung otomatis checkout."
            )
           

        # Tidak ada perubahan status
        return None
