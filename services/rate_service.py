from datetime import datetime, timedelta
from typing import List
from services.api_client import ApiClient


class RateService:
    def __init__(self, api_client: ApiClient):
        self.api_client = api_client

    async def get_rates(self, days: int, currencies: List[str]) -> List[dict]:
        rates = []
        today = datetime.now()
        for i in range(days):
            date = (today - timedelta(days=i)).strftime("%d.%m.%Y")
            try:
                rate_data = await self.api_client.get_rate(date, currencies)
                rates.append({date: rate_data})
            except Exception as e:
                print(f"Ошибка при получении данных за {date}: {e}")
        return rates