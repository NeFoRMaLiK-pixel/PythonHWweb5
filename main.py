import platform
import argparse
import asyncio
import json
from services.rate_service import RateService
from services.api_client import ApiClient
from utils.error_handler import handle_error
from functools import partial
import websockets
from aiofile import AIOFile
from aiopath import AsyncPath


async def handle_client(websocket, path, rate_service):
    print(f"Новое подключение: {path}")
    try:
        async for message in websocket:
            print(f"Получено сообщение: {message}")
            if message.startswith("exchange"):
                parts = message.split()
                days = int(parts[1]) if len(parts) > 1 else 1
                if days < 1 or days > 10:
                    await websocket.send("Ошибка: количество дней должно быть от 1 до 10.")
                    continue

                response = f"Курс за {days} дней: [пример данных]"
                await websocket.send(response)
                print(f"Отправлен ответ: {response}")
    except Exception as e:
        print(f"Ошибка на сервере: {e}")
        await websocket.send(f"Критическая ошибка на сервере: {e}")


async def start_chat_server(rate_service):
    async def wrapped_handle_client(websocket, path):
        await handle_client(websocket, path, rate_service)  # Передаем rate_service

    server = await websockets.serve(
        wrapped_handle_client,  # Передаем обертку
        "localhost",
        8765
    )
    print("Сервер запущен на ws://localhost:8765")
    await server.wait_closed()


async def main():
    # Парсинг аргументов командной строки
    parser = argparse.ArgumentParser(description="Получить курсы валют за последние несколько дней.")
    parser.add_argument(
        "--days", type=int, default=1, help="Количество дней для получения курсов (максимум: 10, по умолчанию: 1)"
    )
    parser.add_argument(
        "--currencies", type=str, nargs="+", default=["USD", "EUR"],
        help="Список валют для получения курсов (по умолчанию: USD, EUR)"
    )
    args = parser.parse_args()

    # Ограничение на количество дней
    if args.days < 1 or args.days > 10:
        print("Ошибка: количество дней должно быть от 1 до 10.")
        return

    # Инициализация API клиента и сервиса
    api_client = ApiClient()
    rate_service = RateService(api_client)

    try:
        # Получение курсов валют
        rates = await rate_service.get_rates(args.days, args.currencies)
        print(json.dumps(rates, ensure_ascii=False, indent=2))
    except Exception as e:
        handle_error(e)

    # Запуск веб-сокет-сервера
    await start_chat_server(rate_service)


if __name__ == "__main__":
    if platform.system() == "Windows":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
