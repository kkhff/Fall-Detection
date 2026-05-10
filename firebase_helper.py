import network
import urequests
import json
import time

def connect_wifi(ssid, password):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.disconnect() 
    time.sleep(1)
    if not wlan.isconnected():
        print('Menghubungkan ke WiFi...')
        wlan.connect(ssid, password)
        for _ in range(20):
            if wlan.isconnected():
                break
            time.sleep(0.5)
            
    if wlan.isconnected():
        print('WiFi Terhubung! IP:', wlan.ifconfig()[0])
        return True
    else:
        print('WiFi Gagal Terhubung.')
        return False

def update_firebase(url, data):
    try:
        if not url.endswith(".json"):
            url += ".json"
            
        header = {'Content-Type': 'application/json'}
        encoded_data = json.dumps(data)
        
        response = urequests.patch(url, data=encoded_data, headers=header)
        
        if response.status_code == 200:
            print("Firebase Updated!")
        else:
            print("Gagal Update. Kode:", response.status_code)
            
        response.close()
    except Exception as e:
        print("Error saat kirim ke Firebase:", e)
