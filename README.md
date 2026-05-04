# Presence Detection

Sistem deteksi kehadiran berbasis wajah secara **real-time** yang berjalan di atas webcam. Aplikasi ini memantau secara berkelanjutan apakah seseorang sedang berada di depan kamera, lalu mencatat dan mempublikasikan event kehadiran — **check-in**, **check-out**, dan **disappeared** — secara otomatis.

Setiap event yang dihasilkan direpresentasikan sebagai objek data terstruktur (`PresentUser`) yang berisi ID perangkat, timestamp, durasi absen, dan status. Struktur ini dirancang agar mudah dikirimkan ke **API eksternal** (misalnya sistem absensi, dashboard monitoring, atau backend HR) melalui HTTP request (seperti `POST /attendance`) setiap kali terjadi perubahan kehadiran.

Aplikasi dibangun menggunakan **Clean Architecture**, memisahkan logika bisnis dari implementasi teknis (kamera, scheduler), sehingga komponen seperti sumber kamera, mekanisme penyimpanan, maupun target pengiriman data (database lokal, REST API, message queue) dapat diganti tanpa mengubah aturan bisnis inti.

---

## Fitur

- Deteksi wajah real-time menggunakan OpenCV Haar Cascade
- Pencatatan event kehadiran: `check_in`, `check_out`, `disappeared`
- Penjadwalan otomatis: check-in pukul 06:00 dan check-out pukul 16:00
- Timeout ketidakhadiran yang dapat dikonfigurasi (default: 12 detik)
- Tampilan live kamera dengan kotak hijau di sekitar wajah yang terdeteksi

---

## Arsitektur

Proyek ini mengikuti **Clean Architecture**, dengan dependensi satu arah dari luar ke dalam:

```
interface → application → domain ← infrastructure
```

```
presence_detection/
├── main.py                          # Entry point
├── requirements.txt
│
├── domain/                          # Aturan bisnis inti (tanpa dependensi eksternal)
│   ├── entities.py                  # Entitas PresentUser
│   └── service.py                   # Interface abstrak CameraService
│
├── application/                     # Use case / logika bisnis
│   ├── scheduler.py                 # (Placeholder, belum diimplementasikan)
│   └── use_cases/
│       ├── check_in.py              # Use case Check-In
│       ├── check_out.py             # Use case Check-Out
│       ├── disappeared.py           # Use case Disappeared
│       └── handle_presence.py       # Orkestrasi state machine kehadiran
│
├── infrastructure/                  # Adapter eksternal (OpenCV, APScheduler)
│   ├── camera_service.py            # Implementasi OpenCV dari CameraService
│   └── scheduler_adapter.py         # Wrapper APScheduler
│
└── interface/                       # Wiring aplikasi (CLI)
    └── cli_app.py                   # Fungsi main() — menghubungkan semua komponen
```

---

## Persyaratan

- Python 3.10+
- Webcam yang terhubung

---

## Instalasi

```bash
git clone <repository-url>
cd presence_detection
pip install -r requirements.txt
```

### Dependensi

| Package         | Fungsi                                                   |
| --------------- | -------------------------------------------------------- |
| `opencv-python` | Akses kamera, deteksi wajah Haar Cascade, tampilan video |
| `apscheduler`   | Penjadwalan cron otomatis (check-in/check-out terjadwal) |

---

## Cara Menjalankan

```bash
python main.py
```

Aplikasi akan:

1. Membuka jendela kamera live dengan kotak hijau di sekitar wajah yang terdeteksi
2. Mencetak event kehadiran ke terminal secara real-time
3. Menjadwalkan check-in otomatis pukul **06:00** dan check-out pukul **16:00**
4. Keluar otomatis jika pengguna tidak terdeteksi selama lebih dari **12 detik**, atau pada pukul 16:00

### Menghentikan Aplikasi

- Tekan **`q`** pada jendela kamera, atau
- Tekan **Ctrl+C** di terminal

---

## Alur Kerja

```
Loop setiap 1 detik
        │
        ▼
detect_presence()
        │
   ┌────┴────┐
   │ Hadir?  │
   └────┬────┘
        │
   ┌────▼───────────────────┐
   │ Sebelumnya tidak hadir │──► check_in / disappeared
   └────────────────────────┘
        │
   ┌────▼───────────────────┐
   │ Sebelumnya hadir       │──► Mulai timer absen
   └────────────────────────┘
        │
   ┌────▼───────────────────────────┐
   │ Timer absen > 12 detik         │──► check_out + exit
   └────────────────────────────────┘
```

### Event yang Dihasilkan

| Event         | Kondisi                                                 |
| ------------- | ------------------------------------------------------- |
| `check_in`    | Pengguna terdeteksi setelah sebelumnya tidak hadir      |
| `disappeared` | Pengguna kembali terdeteksi setelah absen sementara     |
| `check_out`   | Pengguna absen melebihi batas timeout, atau pukul 16:00 |

---

## Contoh Output Terminal

```
PresentUser(device_id='1', timestamp=2026-05-04 08:12:03, duration_seconds=0, status='check_in')
PresentUser(device_id='1', timestamp=2026-05-04 08:15:44, duration_seconds=8, status='disappeared')
PresentUser(device_id='1', timestamp=2026-05-04 16:00:00, duration_seconds=0, status='check_out')
```

---

## Komponen Utama

### `domain/entities.py` — `PresentUser`

Entitas utama yang merepresentasikan satu event kehadiran.

| Field              | Tipe       | Keterangan                                        |
| ------------------ | ---------- | ------------------------------------------------- |
| `device_id`        | `str`      | ID perangkat kamera                               |
| `timestamp`        | `datetime` | Waktu event terjadi                               |
| `duration_seconds` | `int`      | Durasi absen (untuk event `disappeared`)          |
| `status`           | `str`      | `"check_in"`, `"check_out"`, atau `"disappeared"` |

### `infrastructure/camera_service.py` — `OpenCVCameraService`

Implementasi konkret dari `CameraService`. Membuka kamera (indeks 0), melakukan deteksi wajah dengan `haarcascade_frontalface_default.xml`, dan mengembalikan `(True, 0.9)` jika wajah terdeteksi atau `(False, 0.0)` jika tidak.

### `application/use_cases/handle_presence.py` — `HandlePresenceUseCase`

State machine utama yang mengolah hasil deteksi setiap tick dan menentukan event apa yang akan diterbitkan.

---

## Lisensi

MIT License
