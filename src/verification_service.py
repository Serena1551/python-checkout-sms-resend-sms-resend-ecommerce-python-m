"""Checkout verification workflow with a small Infrai REST boundary."""

from dataclasses import dataclass
import json
import os
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


class InfraiClient:
    def __init__(self, key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.key = key or os.environ.get("INFRAI_API_KEY")
        if not self.key:
            raise ValueError("INFRAI_API_KEY is required")
        self.base_url = base_url

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        body = None if payload is None else json.dumps(payload).encode()
        for attempt in range(3):
            request = Request(
                self.base_url + path,
                data=body,
                method=method,
                headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
            )
            try:
                with urlopen(request, timeout=20) as response:
                    status, raw = response.status, response.read()
            except HTTPError as error:
                status, raw = error.code, error.read()
            except URLError as error:
                raise RuntimeError(f"transport error: {error.reason}") from error
            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                if status == 429 and attempt < 2:
                    time.sleep(float(getattr(error, "retry_after", 2 ** attempt)))
                    continue
                raise InfraiError(str(error.get("code", "REQUEST_FAILED")), error, status)
            return envelope.get("data") or {}
        raise RuntimeError("request retries exhausted")

    def resend_sms(self, message_id: str) -> dict[str, Any]:
        return self.request("POST", f"/v1/sms/resend/{message_id}")

    def sms_events(self, message_id: str) -> dict[str, Any]:
        return self.request("GET", f"/v1/sms/events/{message_id}")


@dataclass(frozen=True)
class CheckoutRequest:
    order_id: str
    customer_id: str
    phone: str
    verification_message_id: str
    delivery_state: str
    fulfillment_state: str = "pending"
    receipt_id: str | None = None


@dataclass(frozen=True)
class CustomerOrderUpdate:
    order_id: str
    customer_id: str
    verification_state: str
    fulfillment_state: str
    receipt_id: str | None
    delivery_events: dict[str, Any]


def should_resend(delivery_state: str) -> bool:
    return delivery_state in {"stuck", "queued"}


def resend_stuck_verification(order: CheckoutRequest, client: InfraiClient) -> CustomerOrderUpdate:
    if should_resend(order.delivery_state):
        client.resend_sms(order.verification_message_id)
    events = client.sms_events(order.verification_message_id)
    return CustomerOrderUpdate(
        order_id=order.order_id,
        customer_id=order.customer_id,
        verification_state="resent" if should_resend(order.delivery_state) else "observed",
        fulfillment_state=order.fulfillment_state,
        receipt_id=order.receipt_id,
        delivery_events=events,
    )
