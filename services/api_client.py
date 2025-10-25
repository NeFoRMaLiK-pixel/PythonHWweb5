import aiohttp


class ApiClient:
    BASE_URL = "https://api.privatbank.ua/p24api/exchange_rates?json&date="

    async def get_rate(self, date: str, currencies: list) -> dict:
        url = f"{self.BASE_URL}{date}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status != 200:
                    raise Exception(f"Ошибка API: {response.status}")
                data = await response.json()
                return self._parse_rates(data, currencies)

    def _parse_rates(self, data: dict, currencies: list) -> dict:
        rates = {currency: {} for currency in currencies}
        for rate in data.get("exchangeRate", []):
            if rate.get("currency") in rates:
                rates[rate["currency"]] = {
                    "purchase": rate.get("purchaseRate", "N/A"),
                    "sale": rate.get("saleRate", "N/A"),
                }
        return rates