import time
from machine import I2C
from pms5003 import PMS5003
from ssd1306 import SSD1306_I2C

print("""pms5003_test.py - Continously print all data values.
""")

i2c = I2C(0, sda=machine.Pin(8), scl=machine.Pin(9), freq=400000)
oled = SSD1306_I2C(128, 32, i2c)

oled.fill(0)
oled.text("WIBBLE", 0, 0, 1)
oled.show()

# Manually wake the sensor before handing to library
pin_enable = machine.Pin(3, machine.Pin.OUT)
pin_reset  = machine.Pin(2, machine.Pin.OUT)

pin_enable.value(1)   # SET high = active mode
pin_reset.value(0)    # pulse reset
time.sleep_ms(100)
pin_reset.value(1)
time.sleep_ms(2000)   # give it time to boot

pms5003 = PMS5003(
    uart=machine.UART(1, tx=machine.Pin(4), rx=machine.Pin(5), baudrate=9600),
    pin_enable=pin_enable,
    pin_reset=pin_reset,
    mode="active"
)

def display_values(data):
    pm1   = data.pm_ug_per_m3(1.0)
    pm2_5 = data.pm_ug_per_m3(2.5)
    pm10  = data.pm_ug_per_m3(10)
    status = get_status(pm1, pm2_5, pm10)

    oled.fill(0)
    oled.text("PM1:{} PM2.5:{}".format(pm1, pm2_5), 0, 0, 1)
    oled.text("PM10:{} ug/m3".format(pm10), 0, 10, 1)
    status_x = (128 - len(status) * 8) // 2
    oled.text(status, status_x, 22, 1)
    oled.show()
    
def display_error():
    oled.fill(0)
    oled.text("Read error!", 0, 0, 1)
    oled.text("Retrying...", 0, 16, 1)
    oled.show()
    
def get_status(pm1, pm2_5, pm10):
    """Use the worst reading across all particle sizes."""
    # PM thresholds (WHO guidelines)
    # PM1 has no official WHO limit, using same as PM2.5 as a conservative guide
    if pm10 > 45 or pm2_5 > 15 or pm1 > 15:
        return "DANGER"
    elif pm10 > 15 or pm2_5 > 5 or pm1 > 5:
        return "WARNING"
    else:
        return "SAFE"


while True:
    try:
        data = pms5003.read()
        print(data)
        display_values(data)
    except Exception as e:
        print('Error: ', e)
        display_error()
    time.sleep(1.0)
