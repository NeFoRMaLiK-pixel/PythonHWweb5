import asyncio
import websockets

async def connect_to_server():
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
        # Отправка команды exchange
        await websocket.send("exchange 2")
        response = await websocket.recv()
        print(f"Ответ от сервера: {response}")

asyncio.run(connect_to_server())