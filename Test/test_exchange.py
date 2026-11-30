from utils.currency_converter import CurrencyConverter
import os
from dotenv import load_dotenv
load_dotenv()
print(CurrencyConverter(os.environ["EXCHANGE_RATE_API_KEY"]).convert(1, "MYR", "LKR"))