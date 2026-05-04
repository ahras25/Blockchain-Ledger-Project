"""JSON persistence for local ledgers."""

from __future__ import annotations

import json
from pathlib import Path

from blockchain.ledger import Ledger


def save_ledger(path: str | Path, ledger: Ledger) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(ledger.to_dict(), indent=2, sort_keys=True),
        encoding="utf-8",
    )


def export_ledger_json(path: str | Path, ledger: Ledger) -> None:
    save_ledger(path, ledger)


def load_ledger(path: str | Path) -> Ledger:
    source = Path(path)
    data = json.loads(source.read_text(encoding="utf-8"))
    return Ledger.from_dict(data)

