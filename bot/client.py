"""
Binance Futures Testnet REST API client.
Handles authentication (HMAC-SHA256 signing) and HTTP communication.
"""

import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode

import httpx
from dotenv import load_dotenv
import os

load_dotenv()

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message}")


class BinanceClient:
    """
    Lightweight REST client for Binance Futures Testnet (USDT-M).

    Handles request signing and provides a clean interface
    for placing orders via POST /fapi/v1/order.
    """

    def __init__(self, api_key: str | None = None, api_secret: str | None = None):
        self.api_key = api_key or os.getenv("BINANCE_TESTNET_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_TESTNET_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials not found. "
                "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET "
                "in your .env file or pass them directly."
            )

        self._http = httpx.Client(
            base_url=BASE_URL,
            headers={"X-MBX-APIKEY": self.api_key},
            timeout=10.0,
        )

        # Sync with server time to avoid timestamp errors (-1021)
        self._time_offset = self._calc_time_offset()

    def _calc_time_offset(self) -> int:
        """
        Calculate the offset between local time and Binance server time.
        This prevents -1021 'Timestamp outside of recvWindow' errors.
        """
        try:
            resp = self._http.get("/fapi/v1/time")
            server_time = resp.json()["serverTime"]
            local_time = int(time.time() * 1000)
            offset = server_time - local_time
            logger.debug("Server time offset: %dms", offset)
            return offset
        except Exception as e:
            logger.warning("Could not sync server time: %s. Using local time.", e)
            return 0

    def _sign(self, params: dict) -> dict:
        """
        Add timestamp and HMAC-SHA256 signature to request parameters.

        Binance requires:
        1. A `timestamp` param (server time in ms, synced with server)
        2. A `signature` param = HMAC-SHA256(query_string, secret_key)
        """
        params["timestamp"] = int(time.time() * 1000) + self._time_offset
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def place_order(self, **params) -> dict:
        """
        Place an order on Binance Futures Testnet.

        Sends POST /fapi/v1/order with signed parameters.

        Args:
            **params: Order parameters (symbol, side, type, quantity, etc.)

        Returns:
            dict: API response with order details.

        Raises:
            BinanceAPIError: If the API returns an error.
            httpx.RequestError: On network failures.
        """
        endpoint = "/fapi/v1/order"

        # Log request (mask the signature for security)
        log_params = {k: v for k, v in params.items() if k != "signature"}
        logger.info("Placing order: %s", log_params)

        signed_params = self._sign(params)

        try:
            response = self._http.post(endpoint, params=signed_params)
        except httpx.RequestError as e:
            logger.error("Network error while placing order: %s", e)
            raise

        data = response.json()

        if response.status_code != 200:
            error_code = data.get("code", response.status_code)
            error_msg = data.get("msg", "Unknown error")
            logger.error(
                "API error [%s]: %s (HTTP %s)", error_code, error_msg, response.status_code
            )
            raise BinanceAPIError(response.status_code, error_code, error_msg)

        logger.info("Order placed successfully. Order ID: %s", data.get("orderId"))
        logger.debug("Full response: %s", data)

        return data

    def close(self):
        """Close the HTTP client."""
        self._http.close()
