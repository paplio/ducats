from __future__ import annotations

from ducats.adapters.broker.interfaces import BrokerPort
from ducats.domain.contracts import Fill, OrderIntent


class LiveBroker(BrokerPort):
    def place_order(self, intent: OrderIntent) -> Fill:
        raise NotImplementedError("Live broker adapter will be implemented with Kite Connect.")
