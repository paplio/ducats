from __future__ import annotations

from typing import Protocol

from ducats.domain.contracts import Fill, OrderIntent


class BrokerPort(Protocol):
    def place_order(self, intent: OrderIntent) -> Fill:
        ...
