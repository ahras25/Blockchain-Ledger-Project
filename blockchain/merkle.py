"""Merkle tree construction and proof helpers."""

from __future__ import annotations

import hashlib


EMPTY_HASH = hashlib.sha256(b"").hexdigest()


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def hash_pair(left: str, right: str) -> str:
    return _sha256(left + right)


def build_merkle_tree(transaction_hashes: list[str]) -> list[list[str]]:
    if not transaction_hashes:
        return [[EMPTY_HASH]]

    tree = [transaction_hashes[:]]
    current = transaction_hashes[:]

    while len(current) > 1:
        if len(current) % 2 == 1:
            current.append(current[-1])
        next_level = [
            hash_pair(current[index], current[index + 1])
            for index in range(0, len(current), 2)
        ]
        tree.append(next_level)
        current = next_level

    return tree


def build_merkle_root(transaction_hashes: list[str]) -> str:
    return build_merkle_tree(transaction_hashes)[-1][0]


def generate_merkle_proof(
    transaction_hashes: list[str], target_hash: str
) -> list[dict[str, str]]:
    if target_hash not in transaction_hashes:
        raise ValueError("Target transaction hash is not in the block.")

    proof: list[dict[str, str]] = []
    current = transaction_hashes[:]
    target_index = current.index(target_hash)

    while len(current) > 1:
        if len(current) % 2 == 1:
            current.append(current[-1])

        if target_index % 2 == 0:
            sibling_index = target_index + 1
            proof.append({"position": "right", "hash": current[sibling_index]})
        else:
            sibling_index = target_index - 1
            proof.append({"position": "left", "hash": current[sibling_index]})

        next_level = [
            hash_pair(current[index], current[index + 1])
            for index in range(0, len(current), 2)
        ]
        target_index //= 2
        current = next_level

    return proof


def verify_merkle_proof(
    target_hash: str, proof: list[dict[str, str]], merkle_root: str
) -> bool:
    computed_hash = target_hash

    for step in proof:
        position = step.get("position")
        sibling_hash = step.get("hash", "")
        if position == "left":
            computed_hash = hash_pair(sibling_hash, computed_hash)
        elif position == "right":
            computed_hash = hash_pair(computed_hash, sibling_hash)
        else:
            return False

    return computed_hash == merkle_root

