import time
import struct
import json
import sqlite3
import paho.mqtt.client as mqtt

from datetime import datetime
from pymodbus.client import ModbusTcpClient


# Configuration
MQTT_BROKER = "127.0.0.1"
MQTT_PORT = 1883
MQTT_TOPIC = "onebook/machine/telemetry"

DATABASE = "machine_data.db"


# MQTT Client
mqtt_client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="onebook_modbus_master"
)


def on_connect(client, userdata, flags, reason_code, properties):
    if not reason_code.is_failure:
        print("Connected to MQTT Broker!")
    else:
        print("MQTT connection failed:", reason_code)


mqtt_client.on_connect = on_connect


# Modbus TCP Client
client = ModbusTcpClient(
    "127.0.0.1",
    port=5020,
    timeout=3
)


# SQLite Database Connection
db_connection = sqlite3.connect(DATABASE)
db_cursor = db_connection.cursor()

print("SQLite database connected successfully!")
print("Connecting to MQTT Broker...")


mqtt_client.connect_async(
    MQTT_BROKER,
    MQTT_PORT,
    60
)

mqtt_client.loop_start()


def send_pending_records():

    if not mqtt_client.is_connected():
        print("MQTT Broker unavailable. Data stored locally.")
        return

    db_cursor.execute("""
    SELECT id, machine_status, cycle_count,
           temperature, timestamp
    FROM machine_telemetry
    WHERE sent_status = 0
    ORDER BY id ASC
    """)

    pending_records = db_cursor.fetchall()

    if not pending_records:
        return

    print("Pending records:", len(pending_records))

    for record in pending_records:

        record_id, status, cycles, temperature, timestamp = record

        telemetry = {
            "machine_status": status,
            "cycle_count": cycles,
            "temperature": temperature,
            "timestamp": timestamp
        }

        json_data = json.dumps(telemetry)

        try:

            result = mqtt_client.publish(
                MQTT_TOPIC,
                json_data,
                qos=1
            )

            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                print("MQTT publish failed:", result.rc)
                break

            result.wait_for_publish(timeout=5)

            if result.is_published():

                db_cursor.execute("""
                UPDATE machine_telemetry
                SET sent_status = 1
                WHERE id = ?
                """, (record_id,))

                db_connection.commit()

                print(
                    "Record",
                    record_id,
                    "published successfully!"
                )

            else:

                print("MQTT acknowledgement not received.")
                print("Record remains pending in SQLite.")
                break

        except Exception as error:

            print("MQTT transmission error:", error)
            print("Data safely stored in SQLite.")
            break


# Main Program
modbus_connected = False

try:

    while True:

        # Reconnect Modbus if disconnected
        if not modbus_connected:

            print("Connecting to Modbus Slave...")

            try:
                modbus_connected = client.connect()

                if modbus_connected:
                    print("Modbus connected successfully!")
                else:
                    print("Modbus unavailable. Retrying...")

            except Exception as error:
                print("Modbus connection error:", error)
                modbus_connected = False

            if not modbus_connected:
                time.sleep(3)
                continue

        try:

            # Read Holding Registers
            result = client.read_holding_registers(
                address=0,
                count=4,
                slave=1
            )

            if result.isError():

                print("Modbus read error:", result)
                client.close()
                modbus_connected = False
                time.sleep(3)
                continue

            registers = result.registers

            status = registers[0]
            cycles = registers[1]

            # Convert two registers into float
            temp_bytes = struct.pack(
                ">HH",
                registers[2],
                registers[3]
            )

            temperature = struct.unpack(
                ">f",
                temp_bytes
            )[0]

            state = "Running" if status == 1 else "Idle"

            # Create JSON Telemetry
            telemetry = {
                "machine_status": state,
                "cycle_count": cycles,
                "temperature": round(temperature, 2),
                "timestamp": datetime.now().isoformat()
            }

            print("\nNew Machine Telemetry:")
            print(json.dumps(telemetry, indent=4))

            # Save data into SQLite
            db_cursor.execute("""
            INSERT INTO machine_telemetry
            (machine_status, cycle_count,
             temperature, timestamp, sent_status)
            VALUES (?, ?, ?, ?, 0)
            """, (
                telemetry["machine_status"],
                telemetry["cycle_count"],
                telemetry["temperature"],
                telemetry["timestamp"]
            ))

            db_connection.commit()

            print("Data saved to SQLite successfully!")

            # Send pending records
            send_pending_records()

        except (ConnectionError, OSError, Exception) as error:

            print("Modbus communication failure:", error)
            print("Data collection paused. Retrying connection...")

            client.close()
            modbus_connected = False

        time.sleep(2)

except KeyboardInterrupt:

    print("\nMaster stopped by user.")

finally:

    client.close()
    mqtt_client.disconnect()
    mqtt_client.loop_stop()
    db_connection.close()

    print("All connections closed successfully.")