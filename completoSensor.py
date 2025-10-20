from machine import I2C, Pin
import time
from pimoroni_bus import SPIBus # type: ignore
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY_2, PEN_RGB332 # type: ignore
import lcd
import struct

# ======== Classe do sensor AHT10 (temperatura e umidade) ========
class AHT10:
    def __init__(self, i2c, address=0x38):
        self.i2c = i2c
        self.addr = address
        self._init_sensor()

    def _init_sensor(self):
        try:
            self.i2c.writeto(self.addr, b'\xBE')
            time.sleep(0.02)
            self.i2c.writeto(self.addr, b'\xE1\x08\x00')
            time.sleep(0.01)
        except:
            print("Erro ao inicializar o AHT10")

    def read(self):
        try:
            self.i2c.writeto(self.addr, b'\xAC\x33\x00')
            time.sleep(0.08)
            data = self.i2c.readfrom(self.addr, 6)
            status = data[0]
            if (status & 0x80) == 0:
                hum = ((data[1] << 12) | (data[2] << 4) | (data[3] >> 4)) * 100 / 1048576
                temp = (((data[3] & 0x0F) << 16) | (data[4] << 8) | data[5]) * 200 / 1048576 - 50
                return round(temp, 2), round(hum, 2)
        except Exception as e:
            print("Erro ao ler AHT10:", e)
        return None, None

# ======== Classe do sensor BMP280 (pressão) ========
class BMP280:
    def __init__(self, i2c, addr=0x76):
        self.i2c = i2c
        self.addr = addr
        self._read_calibration()
        self._configure()

    def _read_calibration(self):
        calib = self.i2c.readfrom_mem(self.addr, 0x88, 24)
        self.dig_T1, self.dig_T2, self.dig_T3, \
        self.dig_P1, self.dig_P2, self.dig_P3, self.dig_P4, self.dig_P5, \
        self.dig_P6, self.dig_P7, self.dig_P8, self.dig_P9 = struct.unpack("<HhhHhhhhhhhh", calib)

    def _configure(self):
        self.i2c.writeto_mem(self.addr, 0xF4, b'\x27')
        self.i2c.writeto_mem(self.addr, 0xF5, b'\xA0')

    def _read_raw_data(self):
        data = self.i2c.readfrom_mem(self.addr, 0xF7, 6)
        pres_raw = (data[0] << 12) | (data[1] << 4) | (data[2] >> 4)
        temp_raw = (data[3] << 12) | (data[4] << 4) | (data[5] >> 4)
        return temp_raw, pres_raw

    def read(self):
        temp_raw, pres_raw = self._read_raw_data()
        var1 = (((temp_raw >> 3) - (self.dig_T1 << 1)) * self.dig_T2) >> 11
        var2 = (((((temp_raw >> 4) - self.dig_T1) * ((temp_raw >> 4) - self.dig_T1)) >> 12) * self.dig_T3) >> 14
        t_fine = var1 + var2
        var1 = t_fine - 128000
        var2 = var1 * var1 * self.dig_P6
        var2 = var2 + ((var1 * self.dig_P5) << 17)
        var2 = var2 + (self.dig_P4 << 35)
        var1 = ((var1 * var1 * self.dig_P3) >> 8) + ((var1 * self.dig_P2) << 12)
        var1 = (((1 << 47) + var1) * self.dig_P1) >> 33
        if var1 == 0:
            return None
        p = 1048576 - pres_raw
        p = int((((p << 31) - var2) * 3125) / var1)
        var1 = (self.dig_P9 * (p >> 13) * (p >> 13)) >> 25
        var2 = (self.dig_P8 * p) >> 19
        p = ((p + var1 + var2) >> 8) + (self.dig_P7 << 4)
        pressure_hpa = p / 25600.0
        return round(pressure_hpa, 2)

# ======== Inicialização dos sensores ========
i2c_temp = I2C(1, scl=Pin(3), sda=Pin(2), freq=400000)
i2c_pressao = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)
sensor_temp = AHT10(i2c_temp)
sensor_pressao = BMP280(i2c_pressao)

# ======== Inicialização do display LCD Pimoroni ========
lcd.LCD()
spibus = SPIBus(cs=17, dc=4, sck=18, mosi=19, bl=9)
display = PicoGraphics(display=DISPLAY_PICO_DISPLAY_2, bus=spibus, pen_type=PEN_RGB332, rotate=0)
display.set_backlight(1.0)
WIDTH, HEIGHT = display.get_bounds()

# ======== Paleta de cores ========
BLACK = display.create_pen(0, 0, 0)
WHITE = display.create_pen(255, 255, 255)
CYAN = display.create_pen(0, 255, 255)
BLUE = display.create_pen(0, 100, 255)
GRAY = display.create_pen(150, 150, 150)
YELLOW = display.create_pen(255, 255, 0)
RED = display.create_pen(255, 0, 0)

# ======== Loop principal ========
while True:
    temp, hum = sensor_temp.read()
    pressao = sensor_pressao.read()

    display.set_pen(BLACK)
    display.clear()

    display.set_pen(YELLOW)
    display.text("=== MONITOR AMBIENTE ===", 10, 10, scale=2)

    if temp is not None and hum is not None:
        display.set_pen(WHITE)
        display.text(f"Temp: {temp:.1f} C", 40, 60, scale=3)
        display.text(f"Umid: {hum:.1f}%", 40, 100, scale=3)
    else:
        display.set_pen(RED)
        display.text("Erro no AHT10", 40, 80, scale=2)

    if pressao is not None:
        display.set_pen(CYAN)
        display.text(f"Pressao: {pressao:.1f} hPa", 40, 160, scale=3)
    else:
        display.set_pen(RED)
        display.text("Erro no BMP280", 40, 160, scale=2)

    display.set_pen(GRAY)
    display.text("Atualizando...", 90, HEIGHT - 25, scale=1)

    display.update()
    time.sleep(2)
