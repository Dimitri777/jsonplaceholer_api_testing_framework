import requests
from config import BASE_URL, TIMEOUT


class APIClient:
    def __init__(self, base_url: str = BASE_URL, timeout: int = TIMEOUT):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def _url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"

    def get(self, path: str, params: dict = None) -> requests.Response:
        return self.session.get(self._url(path), params=params, timeout=self.timeout)

    def post(self, path: str, json: dict = None) -> requests.Response:
        return self.session.post(self._url(path), json=json, timeout=self.timeout)

    def put(self, path: str, json: dict = None) -> requests.Response:
        return self.session.put(self._url(path), json=json, timeout=self.timeout)

    def patch(self, path: str, json: dict = None) -> requests.Response:
        return self.session.patch(self._url(path), json=json, timeout=self.timeout)

    def delete(self, path: str) -> requests.Response:
        return self.session.delete(self._url(path), timeout=self.timeout)
