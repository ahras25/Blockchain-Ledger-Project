"""Detailed validation helpers for blocks and chains."""

from __future__ import annotations

from typing import Any

from blockchain.block import Block, calculate_block_hash
from blockchain.merkle import build_merkle_root
from blockchain.transaction import hash_transaction


def validate_block(block: Block) -> dict[str, Any]:
    issues: list[str] = []
    recalculated_hash = calculate_block_hash(block)
    recalculated_merkle_root = build_merkle_root(
        [hash_transaction(transaction) for transaction in block.transactions]
    )

    if block.hash != recalculated_hash:
        issues.append(f"Block {block.index}: stored hash does not match recalculated hash.")
    if not block.hash.startswith("0" * block.difficulty):
        issues.append(f"Block {block.index}: proof-of-work target is not satisfied.")
    if block.merkle_root != recalculated_merkle_root:
        issues.append(f"Block {block.index}: Merkle root does not match transactions.")

    return {"valid": not issues, "issues": issues}


def validate_block_link(previous_block: Block, current_block: Block) -> dict[str, Any]:
    issues: list[str] = []

    if current_block.previous_hash != previous_block.hash:
        issues.append(
            f"Block {current_block.index}: previous_hash does not match block {previous_block.index} hash."
        )
    if current_block.index != previous_block.index + 1:
        issues.append(
            f"Block {current_block.index}: index should follow block {previous_block.index}."
        )

    return {"valid": not issues, "issues": issues}


def validate_full_chain(chain: list[Block]) -> dict[str, Any]:
    issues: list[str] = []

    if not chain:
        return {"valid": False, "issues": ["Chain is empty."]}

    for block in chain:
        issues.extend(validate_block(block)["issues"])

    for index in range(1, len(chain)):
        issues.extend(validate_block_link(chain[index - 1], chain[index])["issues"])

    return {"valid": not issues, "issues": issues}

