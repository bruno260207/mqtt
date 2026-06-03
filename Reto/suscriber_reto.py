import json
import paho.mqtt.client as mqtt
from pydantic import BaseModel, Field, ValidationError
from datetime import datetime

# Esquema de validación con límites físicos de refrigeración
class LecturaSensor(BaseModel):
    sensor_id: int
    timestamp: float
    valor: float = Field(..., ge=-50.0, le=100.0)  # Límites físicos válidos
    unidad: str

BROKER = "broker.hivemq.com"
PUERTO = 1883
TOPICO = "unmsm/callao/camara/+/telemetria"  # Comodín de un nivel
UMBRAL_PELIGRO = 5.0  # Umbral crítico de cadena de frío

def registrar_error(topico, error, datos_crudos):
    """Guarda errores de validación en log_errores.txt"""
    with open("log_errores.txt", "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now()}]\n")
        f.write(f"Tópico: {topico}\n")
        f.write(f"Datos recibidos: {datos_crudos}\n")
        f.write(f"Error: {error}\n")
        f.write("-" * 50 + "\n")

def on_connect(client, userdata, flags, rc, properties):
    if rc == 0:
        print("Conectado exitosamente al Broker MQTT")
        client.subscribe(TOPICO)
        print(f"Suscrito a: {TOPICO}")
    else:
        print(f"Error de conexión. Código de retorno: {rc}")

def on_message(client, userdata, msg):
    raw_payload = msg.payload.decode()
    topico = msg.topic

    # Extraer ID de cámara del tópico
    id_camara = topico.split("/")[3]

    print(f"\n[SUBSCRIBER] Mensaje recibido - Cámara {id_camara}")

    try:
        datos_json = json.loads(raw_payload)
        lectura = LecturaSensor(**datos_json)

        # Datos válidos — verificar umbral
        print(f"-> Temperatura: {lectura.valor} {lectura.unidad}")

        if lectura.valor > UMBRAL_PELIGRO:
            print(f"🚨 [PELIGRO] ¡Pérdida de cadena de frío en Cámara {id_camara}!")
        else:
            print(f"✅ [OK] Cámara {id_camara} dentro del rango seguro.")

    except json.JSONDecodeError as e:
        mensaje_error = "Formato JSON inválido"
        print(f"[ALERTA] {mensaje_error}")
        registrar_error(topico, mensaje_error, raw_payload)

    except ValidationError as e:
        print(f"[ALERTA DE SEGURIDAD] Violación de integridad de datos en Cámara {id_camara}")
        registrar_error(topico, str(e), raw_payload)

def main():
    cliente = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    cliente.on_connect = on_connect
    cliente.on_message = on_message
    cliente.connect(BROKER, PUERTO, 60)
    cliente.loop_forever()

if __name__ == "__main__":
    main()