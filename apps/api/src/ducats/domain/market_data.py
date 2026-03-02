from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class InstrumentDefinition(BaseModel):
    exchange: str
    tradingsymbol: str
    instrument_token: int
    lot_size: int = Field(gt=0)
    tick_size: float = Field(gt=0)
    expiry: str | None = None
    strike: float | None = None
    instrument_type: str


class MarketDataSnapshot(BaseModel):
    symbol: str
    ltp: float = Field(gt=0)
    bid: float = Field(gt=0)
    ask: float = Field(gt=0)
    oi: int = Field(ge=0)
    volume: int = Field(ge=0)
    timestamp: datetime


class FeatureVector(BaseModel):
    symbol: str
    timestamp: datetime
    mid_price: float
    spread_bps: float
    return_1: float
