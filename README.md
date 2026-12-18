# IIoT-Based Machine Monitoring System

### With Offline Data Buffering and FIFO Backfill

## 1. Project Overview

This project implements an Industrial Internet of Things (IIoT) based machine monitoring system using Modbus TCP communication.

The system collects machine parameters such as machine status, cycle count, and temperature from a simulated industrial machine.

Collected data is converted into JSON telemetry, stored in an SQLite database, and transmitted to a REST API.

When the REST API becomes unavailable, machine data is safely stored locally. Once communication is restored, pending records are automatically transmitted in FIFO (First In, First Out) order.

## 2. Key Features

- Modbus TCP Master-Slave Communication
- Real-Time Machine Data Acquisition
- IEEE-754 Float Temperature Conversion
- JSON Telemetry Generation
- SQLite Local Data Storage
- REST API Communication
- Offline Data Buffering
- Automatic FIFO Backfill
- Online Recovery Mechanism

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main Programming Language |
| PyModbus | Modbus TCP Communication |
| SQLite | Local Database |
| REST API | Data Transmission |
| JSON | Telemetry Format |
| VS Code | Development Environment |

## 4. System Architecture

Industrial Machine Simulator
        |
        v
   Modbus TCP Slave
        |
        v
   Modbus TCP Master
        |
        v
   Data Acquisition
        |
        v
   JSON Telemetry
        |
        v
   SQLite Database
        |
        v
   REST API Server
        |
        v
   Data Reception

If the REST API is unavailable:

Machine Data → SQLite Buffer → FIFO Backfill → REST API

## 5. Machine Parameters

The system monitors three machine parameters:

- Machine Status: Running / Idle
- Cycle Count: Machine production cycles
- Temperature: Floating-point temperature value

Temperature is transmitted using two 16-bit Modbus holding registers in IEEE-754 32-bit floating-point format.

## 6. Database Structure

Database Name: machine_data.db

Table Name: machine_telemetry

| Column | Description |
|---|---|
| id | Unique Record ID |
| machine_status | Running or Idle |
| cycle_count | Production cycle count |
| temperature | Machine temperature |
| timestamp | Data collection time |
| sent_status | Transmission status |

sent_status:
- 0 = Pending
- 1 = Successfully Sent

## 7. Offline Data Buffering

When the REST API is unavailable:

1. The Modbus Master continues collecting machine data.
2. New telemetry is stored in SQLite.
3. Records remain marked as pending.
4. No collected data is intentionally discarded.

## 8. FIFO Backfill Mechanism

When REST API communication is restored:

1. The system retrieves pending records.
2. Records are ordered by ascending database ID.
3. The oldest record is transmitted first.
4. After receiving HTTP 200, its sent_status is updated to 1.
5. The process continues until pending records are transmitted.

## 9. Project Execution

Install dependencies:

    pip install pymodbus==3.8.6

Run the following files in separate terminals.

Terminal 1:

    python modbus_slave.py

Terminal 2:

    python rest_server.py

Terminal 3:

    python modbus_master.py

## 10. Offline Testing

1. Start all three components.
2. Stop the REST API server using Ctrl+C.
3. Keep the Modbus Slave and Master running.
4. Verify that telemetry continues to be stored in SQLite.
5. Restart the REST API server.
6. Verify that pending records are automatically transmitted in FIFO order.

## 11. Project Outcome

Successfully implemented a simulated IIoT machine monitoring system with Modbus TCP communication, local SQLite data buffering, REST API transmission, and automatic FIFO-based offline data recovery.

## 12. Future Enhancements

- MQTT-based communication
- Industrial dashboard
- Real PLC integration
- Machine fault detection
- Cloud-based data monitoring
- Historical trend analysis

---

Developed as part of the IIoT & MES Hardware Engineering Internship.