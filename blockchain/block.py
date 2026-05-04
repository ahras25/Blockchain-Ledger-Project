"""Block model, hashing, and proof-of-work mining."""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
from time import time
from typing import Any

from blockchain.merkle import build_merkle_root
from blockchain.transaction import (
    Transaction,
    hash_transaction,
    transaction_from_dict,
    transaction_to_dict,
)


@dataclass
class Block:
    index: int
    timestamp: float
    transactions: list[Transaction]
    previous_hash: str
    nonce: int
    difficulty: int
    merkle_root: str
    hash: str = field(default="")


def _block_hash_payload(block: Block) -> dict[str, Any]:
    return {
        "index": block.index,
        "timestamp": block.timestamp,
        "transactions": [transaction_to_dict(tx) for tx in block.transactions],
        "previous_hash": block.previous_hash,
        "nonce": block.nonce,
        "difficulty": block.difficulty,
        "merkle_root": block.merkle_root,
    }


def calculate_block_hash(block: Block) -> str:
    serialized = json.dumps(
        _block_hash_payload(block), sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def create_genesis_block(difficulty: int = 3) -> Block:
    block = Block(
        index=0,
        timestamp=0.0,
        transactions=[],
        previous_hash="0" * 64,
        nonce=0,
        difficulty=difficulty,
        merkle_root=build_merkle_root([]),
    )
    return mine_block(block)


def create_block(
    index: int,
    transactions: list[Transaction],
    previous_hash: str,
    difficulty: int = 3,
) -> Block:
    transaction_hashes = [hash_transaction(transaction) for transaction in transactions]
    block = Block(
        index=index,
        timestamp=time(),
        transactions=transactions[:],
        previous_hash=previous_hash,
        nonce=0,
        difficulty=difficulty,
        merkle_root=build_merkle_root(transaction_hashes),
    )
    return block


def mine_block(block: Block) -> Block:
    target_prefix = "0" * block.difficulty
    while True:
        block.hash = calculate_block_hash(block)
        if block.hash.startswith(target_prefix):
            return block
        block.nonce += 1


def block_to_dict(block: Block) -> dict[str, Any]:
    return {
        "index": block.index,
        "timestamp": block.timestamp,
        "transactions": [transaction_to_dict(tx) for tx in block.transactions],
        "previous_hash": block.previous_hash,
        "nonce": block.nonce,
        "difficulty": block.difficulty,
        "merkle_root": block.merkle_root,
        "hash": block.hash,
    }


def block_from_dict(data: dict[str, Any]) -> Block:
    transactions = [
        transaction_from_dict(item) for item in data.get("transactions", [])
    ]
    return Block(
        index=int(data["index"]),
        timestamp=float(data["timestamp"]),
        transactions=transactions,
        previous_hash=str(data["previous_hash"]),
        nonce=int(data["nonce"]),
        difficulty=int(data["difficulty"]),
        merkle_root=str(data["merkle_root"]),
        hash=str(data["hash"]),
    )

