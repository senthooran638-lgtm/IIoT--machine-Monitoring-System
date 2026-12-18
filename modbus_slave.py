import asyncio
import random
import struct
import time

from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusSlaveContext,
    ModbusServerContext,
)
from pymodbus.server import StartAsyncTcpServer


async def main():

    store = ModbusSlaveContext(
        hr=ModbusSequentialDataBlock(0, [0, 0, 0, 0]),

    )

    context = ModbusServerContext(
        slaves=store,
        single=True
    )


    start_time = time.time()
    cycle_count = 0

    async def update_registers():

        nonlocal cycle_count

        last_cycle_time = 0

        while True:

            elapsed = int(time.time() - start_time)

            # Machine status: Running / Idle
            machine_status = 1 if elapsed % 20 < 15 else 0

            # Increase cycle count every 5 seconds
            current_cycle = elapsed // 5

            if current_cycle > last_cycle_time:
                cycle_count = current_cycle
                last_cycle_time = current_cycle

            # Simulated temperature
            temperature = random.uniform(68.5, 85.2)

            # Convert float into two 16-bit registers
            packed = struct.pack(">f", temperature)
            temp_registers = list(struct.unpack(">HH", packed))

            # Update holding registers
            store.setValues(3, 0, [machine_status])
            store.setValues(3, 1, [cycle_count])
            store.setValues(3, 2, temp_registers)

            print(
                f"Status: {machine_status} | "
                f"Cycles: {cycle_count} | "
                f"Temperature: {temperature:.2f} C"
            )

            await asyncio.sleep(1)

    # Start background data update
    asyncio.create_task(update_registers())

    print("Modbus Slave running on 127.0.0.1:5020")

    await StartAsyncTcpServer(
        context=context,
        address=("127.0.0.1", 5020)
    )


if __name__ == "__main__":
    asyncio.run(main())