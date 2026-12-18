import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883
TOPIC = "onebook/machine/telemetry"


def on_connect(client, userdata, flags, reason_code, properties):
    print("Connected to MQTT Broker")

    client.subscribe(TOPIC)
    print("Subscribed to topic:", TOPIC)


def on_message(client, userdata, message):
    print("\nMessage Received:")
    print(message.payload.decode())


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="onebook_subscriber"
)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)

print("Waiting for machine telemetry...")
client.loop_forever()
