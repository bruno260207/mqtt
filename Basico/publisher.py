import time
import random
import json
import paho.mqtt.client as mqtt

# Configuración del Broker Público de Pruebas
BROKER = "broker.hivemq.com"
PUERTO = 1883
TOPICO = "unmsm/fisi/cc/sensor/temperatura"

def conectar_mqtt():
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    print(f"Conectando al broker {BROKER}...")
    client.connect(BROKER, PUERTO, 60)
    return client

def main():
    cliente = conectar_mqtt()
    cliente.loop_start()

    try:
        while True:
            temperatura = round(random.uniform(15.0, 35.0), 2)
            datos_sensor = {
                "sensor_id": 404,
                "timestamp": time.time(),
                "valor": temperatura,
                "unidad": "Celsius"
            }
            mensaje = json.dumps(datos_sensor)
            info = cliente.publish(TOPICO, mensaje, qos=1)
            info.wait_for_publish()
            print(f"[PUBLISHER] Enviado a {TOPICO}: {mensaje}")
            time.sleep(3)

    except KeyboardInterrupt:
        print("\nDeteniendo publicador...")
    finally:
        cliente.loop_stop()
        cliente.disconnect()

if __name__ == "__main__":
    main()