import os
import logging
from datetime import datetime

from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv

load_dotenv()

LOG_FILE = "trading_bot.log"

logger = logging.getLogger("trading_bot")
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler(LOG_FILE)
file_handler.setFormatter(
    logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
)
logger.addHandler(file_handler)


class FuturesClient:
    def __init__(self):
        api_key = os.environ.get("BINANCE_DEMO_API_KEY")
        api_secret = os.environ.get("BINANCE_DEMO_SECRET")

        if not api_key or not api_secret:
            logger.error("Missing API credentials in .env")
            raise ValueError(
                "BINANCE_DEMO_API_KEY and BINANCE_DEMO_SECRET must be set in .env"
            )

        logger.info("Initializing FuturesClient (demo mode)")
        self.client = Client(api_key, api_secret, demo=True)
        logger.info("FuturesClient initialized successfully")

    def place_market_order(self, symbol, side, quantity):
        logger.info(
            "REQUEST: POST /fapi/v1/order - "
            f"symbol={symbol} side={side} type=MARKET quantity={quantity}"
        )

        try:
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type="MARKET",
                quantity=quantity,
            )
            logger.info(
                f"RESPONSE: orderId={order['orderId']} "
                f"status={order['status']} "
                f"executedQty={order['executedQty']}"
            )
            return order

        except BinanceAPIException as e:
            logger.error(f"API_ERROR: code={e.code} msg={e.message}")
            raise
        except Exception as e:
            logger.error(f"REQUEST_ERROR: {e}")
            raise

    def place_limit_order(self, symbol, side, quantity, price):
        logger.info(
            "REQUEST: POST /fapi/v1/order - "
            f"symbol={symbol} side={side} type=LIMIT "
            f"quantity={quantity} price={price}"
        )

        try:
            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type="LIMIT",
                quantity=quantity,
                price=price,
                timeInForce="GTC",
            )
            logger.info(
                f"RESPONSE: orderId={order['orderId']} "
                f"status={order['status']} "
                f"executedQty={order['executedQty']}"
            )
            return order

        except BinanceAPIException as e:
            logger.error(f"API_ERROR: code={e.code} msg={e.message}")
            raise
        except Exception as e:
            logger.error(f"REQUEST_ERROR: {e}")
            raise

    def get_account_balance(self):
        logger.info("REQUEST: GET /fapi/v2/balance")

        try:
            balance = self.client.futures_account_balance()
            logger.info(f"RESPONSE: fetched {len(balance)} assets")
            return balance

        except BinanceAPIException as e:
            logger.error(f"API_ERROR: code={e.code} msg={e.message}")
            raise
        except Exception as e:
            logger.error(f"REQUEST_ERROR: {e}")
            raise
