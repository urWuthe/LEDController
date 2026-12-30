import asyncio
import subprocess
import sys

from bleak import BleakClient, BleakScanner

NAME_PREFIXES = ("ELK-BLE", "MELK", "LEDBLE")
WRITE_CHAR = "0000fff3-0000-1000-8000-00805f9b34fb"

POWER_ON = bytes([0x7E, 0x00, 0x04, 0xF0, 0x00, 0x01, 0xFF, 0x00, 0xEF])
POWER_OFF = bytes([0x7E, 0x00, 0x04, 0x00, 0x00, 0x00, 0xFF, 0x00, 0xEF])

red, green, blue = (255, 0, 0), (0, 255, 0), (0, 0, 255)

async def scan():
    for device in await BleakScanner.discover(timeout=8):
        print(device.address, device.name)

async def connect():
    try:
        device = await BleakScanner.find_device_by_filter(
            lambda d, adv: (d.name or "").upper().startswith(NAME_PREFIXES),
            timeout=8,
        )
        if device is None:
            print("Device not found")
            return None
        client = BleakClient(device)
        await client.connect()
        await send(client, POWER_ON)
        return client
    except Exception as e:
        print("failed to connect:", e)
        return None

async def send(client, data):
    if client is None:
        return None

    try:
        await client.write_gatt_char(WRITE_CHAR, data, response=False)
        await asyncio.sleep(0.1)
    except Exception as e:
        print("failed to send data", e)

async def color(client, rgb):
    await send(client, bytes([0x7E, 0x00, 0x05, 0x03, *rgb, 0x00, 0xEF]))

async def main():
    client = await connect()
    try:
        for rgb in (red, green, blue):
            await color(client, rgb)
            await asyncio.sleep(1)
        return 0 if client else 1

    finally:
        if client:
            await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())