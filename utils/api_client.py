import json
import time

from config.settings import BASE_URL


class ApiClient:
    """Pembungkus APIRequestContext dengan retry saat situs penuh."""

    def __init__(self, request, maksimal=6, jeda=3):
        self.request = request
        self.maksimal = maksimal
        self.jeda = jeda

    def _kirim(self, metode, path, **kwargs):
        respons = None

        for _ in range(self.maksimal):

            respons = getattr(self.request, metode)(
                f"{BASE_URL}{path}",
                **kwargs,
            )

            if (
                respons.status != 503
                and "under heavy load" not in respons.text()
            ):
                return respons

            time.sleep(self.jeda)

        return respons

    def get(self, path, **kwargs):
        return self._kirim("get", path, **kwargs)

    def post(self, path, **kwargs):
        return self._kirim("post", path, **kwargs)

    def delete(self, path, **kwargs):
        return self._kirim("delete", path, **kwargs)

    @staticmethod
    def json(respons):
        try:
            return respons.json()
        except Exception:
            return json.loads(respons.text())
