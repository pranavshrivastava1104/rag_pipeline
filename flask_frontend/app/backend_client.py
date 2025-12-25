from __future__ import annotations

from typing import Any, Dict, Optional

import requests


class BackendError(RuntimeError):
    """Raised when the backend returns an error or is unreachable."""


class BackendClient:
    """Thin HTTP client for the FastAPI backend."""

    def __init__(self, base_url: str, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _url(self, path: str) -> str:
        if not path.startswith("/"):
            path = "/" + path
        return f"{self.base_url}{path}"

    def get_json(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        try:
            r = requests.get(self._url(path), params=params, timeout=self.timeout)
        except requests.RequestException as e:
            raise BackendError(f"Backend request failed: {e}")

        if r.status_code >= 400:
            raise BackendError(_extract_detail(r))
        return r.json()

    def post_json(self, path: str, payload: Dict[str, Any]) -> Any:
        try:
            r = requests.post(self._url(path), json=payload, timeout=self.timeout)
        except requests.RequestException as e:
            raise BackendError(f"Backend request failed: {e}")

        if r.status_code >= 400:
            raise BackendError(_extract_detail(r))
        return r.json()

    def post_file(self, path: str, *, file_obj, filename: str) -> Any:
        files = {"file": (filename, file_obj)}
        try:
            r = requests.post(self._url(path), files=files, timeout=self.timeout)
        except requests.RequestException as e:
            raise BackendError(f"Backend request failed: {e}")

        if r.status_code >= 400:
            raise BackendError(_extract_detail(r))
        return r.json()

    def delete(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        try:
            r = requests.delete(self._url(path), params=params, timeout=self.timeout)
        except requests.RequestException as e:
            raise BackendError(f"Backend request failed: {e}")

        if r.status_code >= 400:
            raise BackendError(_extract_detail(r))
        return r.json() if r.content else {"deleted": True}


def _extract_detail(resp: requests.Response) -> str:
    # Backend returns {"detail": "..."} on errors
    try:
        data = resp.json()
        if isinstance(data, dict) and "detail" in data:
            return str(data["detail"])
        return f"Backend error {resp.status_code}: {data}"
    except Exception:
        return f"Backend error {resp.status_code}: {resp.text}"
