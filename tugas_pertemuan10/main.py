import network
import time
from machine import Pin, PWM
import dht
from umqtt.simple import MQTTClient

SSID = "Wokwi-GUEST"
PASSWORD = ""
MQTT_BROKER = "broker.hivemq.com"
CLIENT_ID = b"esp32_iot_2410020130"

TOPIC_SUHU = b"iot/2410020130/sensor/suhu"
TOPIC_RELAY = b"iot/2410020130/aktuator/relay"
TOPIC_PWM = b"iot/2410020130/aktuator/pwm"

sensor = dht.DHT22(Pin(15))
relay = Pin(26, Pin.OUT)
led_pwm = PWM(Pin(2), freq=1000)
relay.value(0)
led_pwm.duty_u16(0)

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)
while not wlan.isconnected():
    time.sleep(0.5)

def sub_cb(topic, msg):
    pesan = msg.decode()
    if topic == TOPIC_RELAY:
        if pesan == "ON":
            relay.value(1)
        elif pesan == "OFF":
            relay.value(0)
    elif topic == TOPIC_PWM:
        nilai = max(0, min(255, int(float(pesan))))
        led_pwm.duty_u16(int(nilai * 65535 / 255))

client = MQTTClient(CLIENT_ID, MQTT_BROKER)
client.set_callback(sub_cb)
client.connect()
client.subscribe(TOPIC_RELAY)
client.subscribe(TOPIC_PWM)

last_send = time.ticks_ms()

while True:
    client.check_msg()
    if time.ticks_diff(time.ticks_ms(), last_send) >= 3000:
        last_send = time.ticks_ms()
        sensor.measure()
        suhu = str(sensor.temperature())
        client.publish(TOPIC_SUHU, suhu.encode())
        print("Kirim suhu:", suhu)