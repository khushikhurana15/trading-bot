"""
Binance Futures Testnet REST API client wrapper.
All API communication lives here — CLI / orders layers never call requests directly.
"""

import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

logger = setup_logger("trading_bot.client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceFuturesClient:
    """
    Thin wrapper around Binance USDT-M Futures Testnet REST API.

    Handles:
      - HMAC-SHA256 request signing
      - Timestamping
      - HTTP error detection
      - Structured logging of every request/response
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.info("BinanceFuturesClient initialised (base_url=%s)", self.base_url)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, params: Dict[str, Any]) -> str:
        """Generate HMAC-SHA256 signature for the given params dict."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _timestamp(self) -> int:
        """Return current UTC timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _post(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sign and POST to a private endpoint.

        Args:
            endpoint: API path, e.g. '/fapi/v1/order'
            params:   Request parameters (will be signed)

        Returns:
            Parsed JSON response dict

        Raises:
            BinanceAPIError: on API-level errors
            requests.RequestException: on network / HTTP errors
        """
        params["timestamp"] = self._timestamp()
        params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug("POST %s  params=%s", url, {k: v for k, v in params.items() if k != "signature"})

        try:
            response = self.session.post(url, data=params, timeout=10)
        except requests.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise

        self._handle_response(response)
        data = response.json()
        logger.debug("Response from %s: %s", endpoint, data)
        return data

    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """
        Sign and GET from a private endpoint.

        Args:
            endpoint: API path
            params:   Optional query parameters (will be signed)

        Returns:
            Parsed JSON response

        Raises:
            BinanceAPIError: on API-level errors
            requests.RequestException: on network / HTTP errors
        """
        if params is None:
            params = {}
        params["timestamp"] = self._timestamp()
        params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug("GET %s  params=%s", url, {k: v for k, v in params.items() if k != "signature"})

        try:
            response = self.session.get(url, params=params, timeout=10)
        except requests.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise

        self._handle_response(response)
        data = response.json()
        logger.debug("Response from %s: %s", endpoint, data)
        return data

    @staticmethod
    def _handle_response(response: requests.Response) -> None:
        """
        Raise meaningful exceptions for non-2xx or API error responses.

        Args:
            response: requests Response object

        Raises:
            BinanceAPIError: when the JSON body contains an 'code' error field
            requests.HTTPError: for unexpected HTTP status codes
        """
        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            return

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceAPIError(code=data["code"], message=data.get("msg", "Unknown error"))

        response.raise_for_status()

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch account information (balance, positions)."""
        logger.info("Fetching account info")
        return self._get("/fapi/v2/account")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Place a new futures order.

        Args:
            symbol:        Trading pair, e.g. 'BTCUSDT'
            side:          'BUY' or 'SELL'
            order_type:    'MARKET', 'LIMIT', or 'STOP_MARKET'
            quantity:      Order quantity
            price:         Limit price (required for LIMIT orders)
            stop_price:    Stop trigger price (required for STOP_MARKET)
            time_in_force: 'GTC' (default), 'IOC', 'FOK' — for LIMIT orders

        Returns:
            Binance order response dict

        Raises:
            BinanceAPIError: on API error
            requests.RequestException: on network error
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("price is required for LIMIT orders")
            params["price"] = price
            params["timeInForce"] = time_in_force

        if order_type == "STOP_MARKET":
            if stop_price is None:
                raise ValueError("stopPrice is required for STOP_MARKET orders")
            params["stopPrice"] = stop_price

        logger.info(
            "Placing %s %s order — symbol=%s qty=%s price=%s stopPrice=%s",
            side,
            order_type,
            symbol,
            quantity,
            price,
            stop_price,
        )
        return self._post("/fapi/v1/order", params)

    def get_open_orders(self, symbol: Optional[str] = None) -> Any:
        """Fetch all open orders, optionally filtered by symbol."""
        params = {}
        if symbol:
            params["symbol"] = symbol
        logger.info("Fetching open orders (symbol=%s)", symbol or "all")
        return self._get("/fapi/v1/openOrders", params)
