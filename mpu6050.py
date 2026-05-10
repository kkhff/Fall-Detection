import machine

class MPU6050:
    def __init__(self, i2c, addr=0x68):
        self.i2c = i2c
        self.addr = addr
        self.i2c.writeto_mem(self.addr, 0x6B, b'\x00') 
        
    def get_raw_values(self):
        a = self.i2c.readfrom_mem(self.addr, 0x3B, 14)
        return a

    def get_ints(self):
        b = self.get_raw_values()
        res = []
        for i in range(0, 14, 2):
            val = b[i] << 8 | b[i+1]
            if val > 32767:
                val -= 65536
            res.append(val)
        return res

    def get_values(self):
        values = self.get_ints()
        result = {
            "AcX": values[0], "AcY": values[1], "AcZ": values[2],
            "Tmp": values[3] / 340.00 + 36.53,
            "GyX": values[4], "GyY": values[5], "GyZ": values[6],
        }
        return result
