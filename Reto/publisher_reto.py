import time
import random
import json
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PUERTO = 1883

# Tópico dinámico por cámara
def get_topico(id_camara):
    return f"unmsm/callao/camara/{id_camara}/telemetria"

def conectar_mqtt():
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    print(f"Conectando al broker {BROKER}...")
    client.connect(BROKER, PUERTO, 60)
    return client

def main():
    cliente = conectar_mqtt()
    cliente.loop_start()

    camaras = [1, 2]  # 2 cámaras simuladas
    contador = 0

    try:
        while True:
            for id_camara in camaras:
                contador += 1

                # Cada 5 mensajes provoca una falla intencional
                if contador % 5 == 0:
                    # Falla tipo 1: valor fuera de rango físico
                    datos_sensor = {
                        "sensor_id": id_camara,
                        "timestamp": time.time(),
                        "valor": 150.0,  # Temperatura imposible
                        "unidad": "Celsius"
                    }
                    print(f"[FALLA INTENCIONAL] Enviando valor inválido para cámara {id_camara}")
                elif contador % 7 == 0:
                    # Falla tipo 2: texto en lugar de número
                    datos_sensor = {
                        "sensor_id": id_camara,
                        "timestamp": time.time(),
                        "valor": "ERROR_SENSOR",  # String en lugar de float
                        "unidad": "Celsius"
                    }
                    print(f"[FALLA INTENCIONAL] Enviando tipo inválido para cámara {id_camara}")
                else:
                    # Lectura normal entre -2°C y 8°C (refrigeración)
                    temperatura = round(random.uniform(-2.0, 8.0), 2)
                    datos_sensor = {
                        "sensor_id": id_camara,
                        "timestamp": time.time(),
                        "valor": temperatura,
                        "unidad": "Celsius"
                    }

                mensaje = json.dumps(datos_sensor)
                topico = get_topico(id_camara)
                info = cliente.publish(topico, mensaje, qos=1)
                info.wait_for_publish()
                print(f"[PUBLISHER] Cámara {id_camara} -> {topico}: {mensaje}")
                time.sleep(2)

    except KeyboardInterrupt:
        print("\nDeteniendo publicador...")
    finally:
        cliente.loop_stop()
        cliente.disconnect()

if __name__ == "__main__":
    main()