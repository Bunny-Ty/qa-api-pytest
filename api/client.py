import os
from urllib.parse import urlparse

import requests

DEFAULT_BASE_URL = "http://localhost:8091"
ALLOWED_HOSTS = {"localhost", "127.0.0.1"}


class ApiClient:
    """Small wrapper around requests for the local Toolshop API."""

    def __init__(self, base_url=None, token=None):
        self.base_url = (base_url or os.getenv("TOOLSHOP_BASE_URL", DEFAULT_BASE_URL)).rstrip("/")
        if urlparse(self.base_url).hostname not in ALLOWED_HOSTS:
            raise ValueError(f"Tests only run against a local application, got {self.base_url}")

        self.session = requests.Session()
        self.session.headers["Accept"] = "application/json"
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method, path, **kwargs):
        kwargs.setdefault("timeout", 30)
        return self.session.request(method, f"{self.base_url}{path}", **kwargs)

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)

    def put(self, path, **kwargs):
        return self.request("PUT", path, **kwargs)

    def patch(self, path, **kwargs):
        return self.request("PATCH", path, **kwargs)

    def delete(self, path, **kwargs):
        return self.request("DELETE", path, **kwargs)

    def query(self, path, **kwargs):
        return self.request("QUERY", path, **kwargs)