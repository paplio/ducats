from ducats.adapters.market_data.provider import StaticMarketDataProvider


def test_static_market_data_provider_snapshot() -> None:
    provider = StaticMarketDataProvider({"NSE:NIFTY": 22500.0})
    snap = provider.get_snapshot("NSE:NIFTY")
    assert snap.ltp == 22500.0


def test_static_market_data_provider_stream_ticks() -> None:
    provider = StaticMarketDataProvider({"A": 1.0, "B": 2.0})
    ticks = list(provider.stream_ticks(["A", "B"]))
    assert len(ticks) == 2
    assert ticks[0].bid < ticks[0].ask


def test_static_market_data_provider_quote_snapshot() -> None:
    provider = StaticMarketDataProvider({"NSE:NIFTY": 22500.0})
    snap = provider.get_quote_snapshot("NSE:NIFTY")
    assert snap.ltp == 22500.0
    assert snap.bid < snap.ask
