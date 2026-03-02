from __future__ import annotations

import csv
import gzip
from collections.abc import Iterable
from pathlib import Path

from ducats.domain.market_data import InstrumentDefinition


class InstrumentMasterLoader:
    """Loads broker instrument dumps from CSV/CSV.GZ files."""

    def load(self, source_path: str) -> list[InstrumentDefinition]:
        path = Path(source_path)
        if not path.exists():
            raise FileNotFoundError(source_path)
        rows: Iterable[dict[str, str]]
        if path.suffix == ".gz":
            with gzip.open(path, mode="rt", newline="") as handle:
                rows = list(csv.DictReader(handle))
        else:
            with path.open(mode="r", newline="") as handle:
                rows = list(csv.DictReader(handle))
        return [self._row_to_instrument(row) for row in rows]

    def _row_to_instrument(self, row: dict[str, str]) -> InstrumentDefinition:
        expiry = row.get("expiry") or None
        strike = float(row.get("strike") or 0.0)
        return InstrumentDefinition(
            exchange=row["exchange"],
            tradingsymbol=row["tradingsymbol"],
            instrument_token=int(row["instrument_token"]),
            lot_size=int(row["lot_size"]),
            tick_size=float(row["tick_size"]),
            expiry=expiry,
            strike=strike if strike > 0 else None,
            instrument_type=row.get("instrument_type", "UNKNOWN"),
        )
