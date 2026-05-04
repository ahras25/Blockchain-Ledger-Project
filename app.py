"""Application entry point for BlockForge Ledger Lab."""

from __future__ import annotations

from blockchain.ledger import Ledger
from ui.main_window import launch_app


def main() -> None:
    launch_app(Ledger())


if __name__ == "__main__":
    main()

