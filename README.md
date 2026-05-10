# Fall-Detecion: Sistem Deteksi Jatuh IoT (Backend & Firmware)

Sistem pendeteksi jatuh darurat berbasis IoT yang dirancang untuk memantau aktivitas lansia. Dibangun menggunakan MicroPython pada mikrokontroler ESP32-C3, sistem ini mengirimkan data sensor secara *real-time* ke Firebase

## Arsitektur Sistem
Repository ini berisi *firmware* perangkat keras dan logika aliran data (*data streaming*). 
Alur data sistem bekerja sebagai berikut:
`ESP32-C3 (Sensor Fisik)` ➔ `Firebase Realtime Database` 

### Fitur Utama (Logika Backend)
* **Streaming Data Real-time:** Mengirimkan status perangkat dan data metrik baterai ke *cloud database* setiap 60 detik untuk mengoptimalkan penggunaan daya dan *bandwidth*.
* **Algoritma Deteksi Jatuh:** Mengolah data akselerometer MPU6050 (`delta_z`) untuk mendeteksi hentakan atau jatuh secara drastis.
* **Konfirmasi Event-Driven:** Mengimplementasikan jeda validasi selama 30 detik setelah hentakan terdeteksi untuk mencegah alarm palsu (*false alarm*) sebelum memperbarui database.
* **Alarm Darurat Lokal:** Membunyikan buzzer secara otomatis sebagai peringatan awal (bip) dan alarm sirine utama jika status jatuh terkonfirmasi.
* **Sistem Pembatalan (Reset):** Dilengkapi tombol fisik (push button) yang memungkinkan pengguna membatalkan hitungan mundur darurat atau mematikan alarm setelah alat terpicu.

## Rangkaian Hardware
Berikut adalah diagram sirkuit untuk sistem ini:

![Wiring Diagram](assets/fritzing.png)

**Komponen yang Digunakan:**
* Mikrokontroler ESP32-C3 Super Mini
* Sensor Accelerometer/Gyroscope MPU6050
* Modul Charger Baterai TP4056 (dengan IC Proteksi)
* Baterai Li-Po 3.7V 1000mAh
* Active Buzzer & Push Button
* Resistor (untuk pembagi tegangan & indikator LED)

## Prasyarat (Prerequisites)
Sebelum menjalankan program, pastikan Anda telah menyiapkan:
1. **Firebase Project:** Buat project baru di [Firebase Console](https://console.firebase.google.com/).
2. **Realtime Database:** - Aktifkan fitur *Realtime Database*.
   - Pilih lokasi server (disarankan `asia-southeast1` untuk pengguna di Indonesia).
   - Atur **Rules** database menjadi `true` untuk pengujian (atau sesuaikan dengan kebutuhan keamanan Anda):
     ```json
     {
       "rules": {
         ".read": true,
         ".write": true
       }
     }
     ```
3. **Firmware MicroPython:** Pastikan ESP32-C3 sudah di-*flash* dengan firmware MicroPython terbaru.

## Cara Menjalankan (Setup & Instalasi)
1. *Clone repository* ini ke komputer lokal Anda.
2. Buka project menggunakan IDE yang mendukung MicroPython (contoh: Thonny).
3. Buka file `main.py` dan ganti variabel konfigurasi dengan data milik Anda sendiri:
   ```python
   SSID = "NAMA_WIFI_ANDA"
   PASSWORD = "PASSWORD_WIFI_ANDA"
   FIREBASE_URL = "https://<PROJECT-ID-ANDA>.firebasedatabase.app/"
   ```

## Catatan Penting
* **Otomatisasi Database:** Sistem ini menggunakan **Flat Data Structure**. Program akan otomatis menginisialisasi node `isFall`, `battery`, `voltase`, dan `lastUpdate` pada pengiriman data pertama, sehingga tidak diperlukan konfigurasi skema database secara manual.
* **Keamanan:** Pastikan Rules Firebase diatur ke `true` hanya selama masa pengembangan.
* **Kalibrasi Baterai:** Nilai pengali pada fungsi `baca_persen_baterai` mungkin perlu disesuaikan kembali tergantung pada toleransi komponen hardware yang digunakan.