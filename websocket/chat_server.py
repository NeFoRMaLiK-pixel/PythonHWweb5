import asyncio
import websockets
from aiofile import AIOFile
from aiopath import AsyncPath
from functools import partial


async def handle_client(websocket, path, rate_service):
    async for message in websocket:
        if message.startswith("exchange"):
            parts = message.split()
            days = int(parts[1]) if len(parts) > 1 else 1
            if days < 1 or days > 10:
                await websocket.send("Ошибка: количество дней должно быть от 1 до 10.")
                continue

            rates = await rate_service.get_rates(days, ["USD", "EUR"])
            response = "\n".join([f"{date}: {data}" for rate in rates for date, data in rate.items()])
            await websocket.send(response)

            # Логирование команды
            log_path = AsyncPath("exchange_log.txt")
            async with AIOFile(log_path, "a") as log_file:
                await log_file.write(f"Команда: {message}, Ответ: {response}\n")


async def start_chat_server(rate_service):
    server = await websockets.serve(
        partial(handle_client, rate_service=rate_service),
        "localhost",
        8765  # Убедитесь, что порт совпадает
    )
    print("Сервер запущен на ws://localhost:8765")
    await server.wait_closed()