import os
from typing import List
from langchain.tools import tool
from dotenv import load_dotenv

from utils.currency_converter import CurrencyConverter

class CurrencyConverterTool:
    def __init__(self):
        load_dotenv()
        self.api_key = os.environ.get("EXCHANGE_RATE_API_KEY")
        self.currency_service = CurrencyConverter(self.api_key)
        self.currency_converter_tool_list = self._setup_tools()

    def _setup_tools(self) -> List:
        """Setup all tools for the currency converter tool"""
        @tool
        def convert_currency(amount:float, from_currency:str, to_currency:str = "LKR") -> str:
            """Convert amount from one currency to another"""
            try:
                from_c = from_currency.strip().upper()
                to_c = to_currency.strip().upper()
                converted = self.currency_service.convert(float(amount), from_c, to_c)

                return f"{float(amount):,.2f} {from_c} = {converted:,.2f} {to_c}"
            
            except Exception as e:
                return f"Could not convert {from_currency} to {to_currency}: {e}"

            # return self.currency_service.convert(amount, from_currency, to_currency)


        @tool
        def get_exchange_rate(from_currency: str, to_currency: str = "LKR") -> str:
            """Get the exchange rate from a local currency (for example MYR) to LKR.
            Call this once per trip, then use the rate to convert every price in the plan."""
            try:
                from_c = from_currency.strip().upper()
                to_c = to_currency.strip().upper()
                rate = self.currency_service.convert(1.0, from_c, to_c)
                return f"1 {from_c} = {rate:,.2f} {to_c}"
            except Exception as e:
                return f"Could not get the rate for {from_currency} to {to_currency}: {e}"

        return [convert_currency, get_exchange_rate]