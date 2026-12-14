"""Small typed client for the two email operations used by the example."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: object, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status


@dataclass(frozen=True)
class EmailReceipt:
    message_id: str


class InfraiEmailClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, query: dict[str, str] | None = None, body: dict[str, str] | None = None) -> dict:
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{urlencode(query)}"
        request = Request(
            url,
            method=method,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            data=json.dumps(body).encode() if body is not None else None,
        )
        for attempt in range(3):
            try:
                with urlopen(request, timeout=20) as response:
                    status = response.status
                    headers = response.headers
                    raw = response.read()
            except HTTPError as error:
                status = error.code
                headers = error.headers
                raw = error.read()
            except URLError as error:
                raise RuntimeError(f"Infrai transport error: {error.reason}") from error
            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                code = detail.get("code", "REQUEST_REJECTED") if isinstance(detail, dict) else "REQUEST_REJECTED"
                if status == 429 and attempt < 2:
                    delay = float(headers.get("Retry-After", 2 ** attempt))
                    time.sleep(delay)
                    continue
                raise InfraiError(code, detail, status)
            return envelope
        raise RuntimeError("request retry budget exhausted")

    def send(self, to: str, subject: str, body: str) -> EmailReceipt:
        # The reusable call shape is infrai.email.send; this method keeps it typed.
        envelope = self._request("POST", "/v1/email/send", body={"to": to, "subject": subject, "body": body})
        return EmailReceipt(message_id=str(envelope["data"]["message_id"]))

    def events(self, message_id: str) -> list[dict[str, object]]:
        envelope = self._request("GET", "/v1/email/event/list", query={"message_id": message_id})
        data = envelope.get("data", [])
        return data if isinstance(data, list) else []
