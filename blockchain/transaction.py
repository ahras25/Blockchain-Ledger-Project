"""Transaction model and helpers."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from time import time
from typing import Any


@dataclass
class Transaction:
    tx_id: str
    sender: str
    recipient: str
    amount: float
    memo: str
    timestamp: float


def _transaction_payload(
    sender: str, recipient: str, amount: float, memo: str, timestamp: float
) -> dict[str, Any]:
    return {
        "sender": sender,
        "recipient": recipient,
        "amount": amount,
        "memo": memo,
        "timestamp": timestamp,
    }


def _hash_payload(payload: dict[str, Any]) -> str:
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def create_transaction(
    sender: str, recipient: str, amount: float | str, memo: str = ""
) -> Transaction:
    sender = str(sender).strip()
    recipient = str(recipient).strip()
    memo = str(memo).strip()

    if not sender:
        raise ValueError("Sender is required.")
    if not recipient:
        raise ValueError("Recipient is required.")

    try:
        numeric_amount = float(amount)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a number.") from None

    if numeric_amount <= 0:
        raise ValueError("Amount must be positive.")

    timestamp = time()
    payload = _transaction_payload(sender, recipient, numeric_amount, memo, timestamp)
    tx_id = _hash_payload(payload)
    return Transaction(
        tx_id=tx_id,
        sender=sender,
        recipient=recipient,
        amount=numeric_amount,
        memo=memo,
        timestamp=timestamp,
    )


def transaction_to_dict(transaction: Transaction) -> dict[str, Any]:
    return {
        "tx_id": transaction.tx_id,
        "sender": transaction.sender,
        "recipient": transaction.recipient,
        "amount": transaction.amount,
        "memo": transaction.memo,
        "timestamp": transaction.timestamp,
    }


def transaction_from_dict(data: dict[str, Any]) -> Transaction:
    sender = str(data.get("sender", "")).strip()
    recipient = str(data.get("recipient", "")).strip()
    memo = str(data.get("memo", "")).strip()
    timestamp = float(data.get("timestamp", time()))
    amount = float(data.get("amount", 0))

    if not sender:
        raise ValueError("Transaction sender is required.")
    if not recipient:
        raise ValueError("Transaction recipient is required.")
    if amount <= 0:
        raise ValueError("Transaction amount must be positive.")

    expected_id = _hash_payload(
        _transaction_payload(sender, recipient, amount, memo, timestamp)
    )
    tx_id = str(data.get("tx_id") or expected_id)
    return Transaction(
        tx_id=tx_id,
        sender=sender,
        recipient=recipient,
        amount=amount,
        memo=memo,
        timestamp=timestamp,
    )


def hash_transaction(transaction: Transaction) -> str:
    return _hash_payload(transaction_to_dict(transaction))

