import os
import time
import requests
from typing import Any, Dict, Optional
from crewai_tools import BaseTool


class AmadeusFlightOffersTool(BaseTool):
    """
    Tool Amadeus (Flight Offers Search - sandbox/prod selon AMADEUS_BASE_URL).
    """

    name: str = "amadeus_flight_offers"
    description: str = (
        "Search flight offers using Amadeus. "
        "Input JSON: {"
        "'origin':'PAR', 'destination':'LON', 'departure_date':'2026-02-10', "
        "'return_date':'2026-02-15' (optional), 'adults':1 (optional), 'currency':'EUR' (optional)"
        "}"
    )

    _token: Optional[str] = None
    _token_exp: float = 0.0

    def _get_base_url(self) -> str:
        # par défaut: sandbox
        return os.getenv("AMADEUS_BASE_URL", "https://test.api.amadeus.com")

    def _get_token(self) -> str:
        # cache token
        if self._token and time.time() < self._token_exp:
            return self._token

        client_id = os.getenv("AMADEUS_CLIENT_ID")
        client_secret = os.getenv("AMADEUS_CLIENT_SECRET")
        if not client_id or not client_secret:
            raise ValueError("AMADEUS_CLIENT_ID / AMADEUS_CLIENT_SECRET manquants dans .env")

        url = f"{self._get_base_url()}/v1/security/oauth2/token"
        r = requests.post(
            url,
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=20,
        )
        r.raise_for_status()
        data = r.json()

        self._token = data["access_token"]
        # buffer 30s
        self._token_exp = time.time() + float(data.get("expires_in", 1800)) - 30
        return self._token

    def _run(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: Optional[str] = None,
        adults: int = 1,
        currency: str = "EUR",
        max_results: int = 10,
    ) -> Dict[str, Any]:
        token = self._get_token()
        base = self._get_base_url()

        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": departure_date,
            "adults": adults,
            "currencyCode": currency,
            "max": max_results,
        }
        if return_date:
            params["returnDate"] = return_date

        url = f"{base}/v2/shopping/flight-offers"
        r = requests.get(
            url,
            params=params,
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()

        # petite normalisation: top offers
        offers = []
        for item in data.get("data", [])[:max_results]:
            price = item.get("price", {}).get("total")
            itineraries = item.get("itineraries", [])
            seg_count = sum(len(it.get("segments", [])) for it in itineraries)
            offers.append(
                {
                    "id": item.get("id"),
                    "price_total": price,
                    "currency": item.get("price", {}).get("currency"),
                    "itineraries": len(itineraries),
                    "segments_total": seg_count,
                    "raw": item,
                }
            )

        return {
            "query": {
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "return_date": return_date,
                "adults": adults,
                "currency": currency,
                "max_results": max_results,
            },
            "offers": offers,
            "raw": data,
        }