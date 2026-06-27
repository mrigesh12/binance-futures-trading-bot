"""Binance Futures Testnet REST API client."""

import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logging

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logging()


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")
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
        logger.debug("BinanceClient initialised. Base URL: %s", self.base_url)

    # ------------------------------------------------------------------
    # Signing helpers
    # ------------------------------------------------------------------

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    # ------------------------------------------------------------------
    # Low-level HTTP methods
    # ------------------------------------------------------------------

    def _get(self, path: str, params: Optional[Dict] = None, signed: bool = False):
        params = params or {}
        if signed:
            params = self._sign(params)
        url = f"{self.base_url}{path}"
        logger.debug("GET %s | params: %s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.get(url, params=params, timeout=10)
        except requests.exceptions.RequestException as exc:
            logger.error("Network error during GET %s: %s", url, exc)
            raise
        return self._handle_response(resp)

    def _post(self, path: str, params: Optional[Dict] = None, signed: bool = True):
        params = params or {}
        if signed:
            params = self._sign(params)
        url = f"{self.base_url}{path}"
        logger.debug("POST %s | params: %s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.post(url, data=params, timeout=10)
        except requests.exceptions.RequestException as exc:
            logger.error("Network error during POST %s: %s", url, exc)
            raise

        return self._handle_response(resp)

    def _handle_response(self, resp: requests.Response) -> Dict:
        logger.debug("Response [%s]: %s", resp.status_code, resp.text[:500])
        try:
            data = resp.json()
        except ValueError:
            resp.raise_for_status()
            raise

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        if not resp.ok:
            resp.raise_for_status()

        return data

    # ------------------------------------------------------------------
    # Public endpoints
    # ------------------------------------------------------------------

    def ping(self) -> bool:
        """Test connectivity to the API."""
        try:
            self._get("/fapi/v1/ping")
            logger.info("API ping successful.")
            return True
        except Exception as exc:
            logger.error("Ping failed: %s", exc)
            return False

    def get_exchange_info(self) -> Dict:
        return self._get("/fapi/v1/exchangeInfo")

    # ------------------------------------------------------------------
    # Signed (private) endpoints
    # ------------------------------------------------------------------

    def get_account(self) -> Dict:
        return self._get("/fapi/v2/account", signed=True)

    def place_order(self, **kwargs) -> Dict:
        """Place a new order. kwargs are forwarded directly as POST params."""
        logger.info("Placing order: %s", kwargs)
        result = self._post("/fapi/v1/order", params=kwargs)
        logger.info("Order response: %s", result)
        return result
