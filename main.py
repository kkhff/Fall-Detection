import machine
import time
import ntptime
from mpu6050 import MPU6050
from machine import ADC, Pin
import firebase_helper

# --- 1. KONFIGURASI ---
SSID = "NAMA_WIFI_ANDA"
PASSWORD = "PASSWORD_WIFI_ANDA"
FIREBASE_URL = "https://<PROJECT-ID-ANDA>.firebasedatabase.app/"

# --- 2. SETUP HARDWARE ---
i2c = machine.I2C(0, scl=machine.Pin(9), sda=machine.Pin(8))
mpu = MPU6050(i2c)
button = machine.Pin(7, machine.Pin.IN, machine.Pin.PULL_UP)
buzzer = machine.PWM(machine.Pin(5))
buzzer.duty(0)
battery_pin = ADC(Pin(1))
battery_pin.atten(ADC.ATTN_11DB)
led_indikator = machine.Pin(6, machine.Pin.OUT) 
led_indikator.value(1)

# --- 3. FUNGSI PENDUKUNG ---
def get_now():
    try:
        ntptime.settime()
        t = time.localtime(time.time() + 7 * 3600)
        return "{:02d}:{:02d}:{:02d}".format(t[3], t[4], t[5])
    except:
        return "00:00:00"

def baca_persen_baterai():
    nilai_raw = battery_pin.read()
    voltase = nilai_raw * 0.00161 
    persen = int((voltase - 3.2) / (4.2 - 3.2) * 100)
    if persen > 100: persen = 100
    if persen < 0: persen = 0
    return persen, voltase

def alert_sound(mode):
    if mode == "short":
        buzzer.freq(800)
        buzzer.duty(512)
        time.sleep(0.05)
        buzzer.duty(0)
    elif mode == "emergency":
        buzzer.freq(1500)
        buzzer.duty(512)
        time.sleep(0.2)
        buzzer.duty(0)
    else:
        buzzer.duty(0)

# --- 4. KONEKSI & INISIALISASI ---
print("Connecting to WiFi...")
if firebase_helper.connect_wifi(SSID, PASSWORD):
    print("System Online at", get_now())
    firebase_helper.update_firebase(FIREBASE_URL, {"isFall": False, "lastUpdate": "Online"})

last_z = mpu.get_values()["AcZ"]
status_jatuh = False
last_battery_update = -60

# --- 5. LOOP UTAMA ---
while True:
    try:
        current_data = mpu.get_values()
        current_z = current_data["AcZ"]
        delta_z = abs(current_z - last_z)

        if not status_jatuh and delta_z > 10000:
            print("!!! HENTAKAN TERDETEKSI !!!")
            time.sleep(1.5)
            check_data = mpu.get_values()
            if abs(check_data["AcZ"]) < 6000:
                print("JATUH TERDETEKSI. Konfirmasi 5 detik...")
                is_cancelled = False
                start_wait = time.time()
                while time.time() - start_wait < 5:
                    alert_sound("short")
                    if button.value() == 0:
                        print("DIBATALKAN")
                        is_cancelled = True
                        break
                    time.sleep(1)
                
                if not is_cancelled:
                    status_jatuh = True
                    waktu_jatuh = get_now()
                    firebase_helper.update_firebase(FIREBASE_URL, {
                        "isFall": True,
                        "lastUpdate": waktu_jatuh
                    })

        if status_jatuh:
            alert_sound("emergency")
            if button.value() == 0:
                status_jatuh = False
                alert_sound("off")
                firebase_helper.update_firebase(FIREBASE_URL, {"isFall": False})
                time.sleep(1)
                
        if time.time() - last_battery_update > 60:
            persentase, v_baca = baca_persen_baterai()
            print("Baterai: {}% ({:.2f}V)".format(persentase, v_baca))
            firebase_helper.update_firebase(FIREBASE_URL, {
                "battery": persentase,
                "voltase": v_baca
            })
            last_battery_update = time.time()

        last_z = current_z
        time.sleep(0.1)

    except Exception as e:
        print("Error:", e)
        time.sleep(1)