
from machine import I2C, Pin
import time
from pimoroni_bus import SPIBus # type: ignore
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY_2, PEN_RGB332 # type: ignore
import lcd

# ======== Classe do sensor AHT10 ========
class AHT10:
    def __init__(self, i2c, address=0x38):
        self.i2c = i2c
        self.addr = address
        self._init_sensor()

    def _init_sensor(self):
        try:
            self.i2c.writeto(self.addr, b'\xBE')  # Reset
            time.sleep(0.02)
            self.i2c.writeto(self.addr, b'\xE1\x08\x00')  # Calibração
            time.sleep(0.01)
        except Exception as e:
            print("Erro ao inicializar o AHT10:", e)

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

# ======== Inicialização do I2C e sensor ========
i2c_temp = I2C(1, scl=Pin(3), sda=Pin(2), freq=400000)
sensor = AHT10(i2c_temp)

# ======== Inicialização do display LCD Pimoroni ========
lcd.LCD()  # Inicializa periférico LCD (conectado direto)
spibus = SPIBus(cs=17, dc=4, sck=18, mosi=19, bl=9)
display = PicoGraphics(display=DISPLAY_PICO_DISPLAY_2, bus=spibus, pen_type=PEN_RGB332, rotate=0)
display.set_backlight(1.0)
WIDTH, HEIGHT = display.get_bounds()

# ======== Paleta de cores ========
BLACK = display.create_pen(0, 0, 0)
WHITE = display.create_pen(255, 255, 255)
BLUE = display.create_pen(0, 150, 255)
GREEN = display.create_pen(0, 230, 100)
RED = display.create_pen(255, 80, 80)
GRAY = display.create_pen(80, 80, 80)
CYAN = display.create_pen(0, 255, 255)
ORANGE = display.create_pen(255, 160, 40)

# ======== Função para desenhar UI ========
def draw_ui(temp, hum):
    display.set_pen(BLACK)
    display.clear()

    # Título
    display.set_pen(CYAN)
    display.text("MONITOR AMBIENTE", 35, 10, scale=2)

    # Moldura da área de leitura
    display.set_pen(GRAY)
    display.rectangle(10, 45, WIDTH - 20, HEIGHT - 60)

    # Temperatura
    display.set_pen(ORANGE)
    display.text("Temperatura", 25, 60, scale=2)
    display.set_pen(WHITE)
    display.text(f"{temp:.1f} °C", 60, 90, scale=3)

    # Umidade
    display.set_pen(BLUE)
    display.text(" Umidade", 25, 140, scale=2)
    display.set_pen(WHITE)
    display.text(f"{hum:.1f} %", 70, 170, scale=3)

    # Rodapé
    display.set_pen(GRAY)
    display.text("Sensor: AHT10", 10, HEIGHT - 25, scale=1)

    display.update()

def draw_error():
    display.set_pen(RED)
    display.clear()
    display.text("ERRO AO LER SENSOR!", 15, HEIGHT // 2 - 10, scale=2)
    display.update()

# ======== Loop principal ========
while True:
    temp, hum = sensor.read()
    if temp is not None:
        draw_ui(temp, hum)
    else:
        draw_error()
    time.sleep(1.5)
