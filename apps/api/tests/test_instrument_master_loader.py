from __future__ import annotations

from pathlib import Path

from ducats.adapters.market_data.instrument_master import InstrumentMasterLoader


def test_instrument_master_loader_reads_csv(tmp_path: Path) -> None:
    csv_path = tmp_path / "instruments.csv"
    csv_path.write_text(
        "instrument_token,exchange,tradingsymbol,lot_size,tick_size,expiry,strike,instrument_type\n"
        "12345,NFO,NIFTY26MAR22500CE,65,0.05,2026-03-31,22500,CE\n",
        encoding="utf-8",
    )

    instruments = InstrumentMasterLoader().load(str(csv_path))
    assert len(instruments) == 1
    assert instruments[0].instrument_token == 12345
    assert instruments[0].lot_size == 65
