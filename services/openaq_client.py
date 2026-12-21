
import requests

from config.settings import settings


class OpenAQClient:

    def __init__(self):

        if not settings.OPENAQ_API_KEY:
            raise ValueError(
                "OPENAQ_API_KEY is missing from .env"
            )

        self.base_url = settings.OPENAQ_BASE_URL

        self.session = requests.Session()

        self.session.headers.update({
            "X-API-Key": settings.OPENAQ_API_KEY,
            "Accept": "application/json"
        })

    def get(self, endpoint, params=None):

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        response = self.session.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    def get_all(self, endpoint, params=None, limit=1000):

        all_results = []
        page = 1

        while True:

            query_params = dict(params or {})

            query_params.update({
                "limit": limit,
                "page": page
            })

            response = self.get(
                endpoint,
                params=query_params
            )

            results = response.get("results", [])

            all_results.extend(results)

            meta = response.get("meta", {})
            found = meta.get("found")

            if not results:
                break

            if found is not None and len(all_results) >= int(found):
                break

            if len(results) < limit:
                break

            page += 1

        return all_results

    def test_connection(self):

        return self.get(
            "locations",
            params={"limit": 1}
        )


openaq_client = OpenAQClient()
