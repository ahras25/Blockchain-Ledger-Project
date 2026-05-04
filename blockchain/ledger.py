"""Ledger orchestration for the local blockchain simulator."""

from __future__ import annotations

from typing import Any

from blockchain.block import (
    Block,
    block_from_dict,
    block_to_dict,
    create_block,
    create_genesis_block,
    mine_block,
)
from blockchain.transaction import Transaction, transaction_from_dict, transaction_to_dict
from blockchain.validation import validate_full_chain


class Ledger:
    def __init__(self, difficulty: int = 3) -> None:
        self.difficulty = difficulty
        self.chain: list[Block] = [create_genesis_block(difficulty)]
        self.pending_transactions: list[Transaction] = []

    def add_transaction(self, transaction: Transaction) -> None:
        self.pending_transactions.append(transaction)

    def remove_pending_transaction(self, tx_id: str) -> bool:
        before = len(self.pending_transactions)
        self.pending_transactions = [
            transaction
            for transaction in self.pending_transactions
            if transaction.tx_id != tx_id
        ]
        return len(self.pending_transactions) != before

    def clear_pending_transactions(self) -> None:
        self.pending_transactions.clear()

    def mine_pending_transactions(self) -> Block:
        latest_block = self.get_latest_block()
        block = create_block(
            index=latest_block.index + 1,
            transactions=self.pending_transactions,
            previous_hash=latest_block.hash,
            difficulty=self.difficulty,
        )
        mined_block = mine_block(block)
        self.chain.append(mined_block)
        self.pending_transactions.clear()
        return mined_block

    def get_latest_block(self) -> Block:
        return self.chain[-1]

    def validate_chain(self) -> dict[str, Any]:
        return validate_full_chain(self.chain)

    def tamper_block(self, block_index: int, field_name: str, new_value: Any) -> None:
        if block_index <= 0 or block_index >= len(self.chain):
            raise ValueError("Only mined blocks after genesis can be tampered with.")

        block = self.chain[block_index]
        if field_name == "previous_hash":
            block.previous_hash = str(new_value)
        elif field_name == "first_transaction_amount":
            if not block.transactions:
                raise ValueError("Selected block has no transactions to tamper with.")
            block.transactions[0].amount = float(new_value)
        elif field_name == "nonce":
            block.nonce = int(new_value)
        else:
            raise ValueError("Unsupported tamper field.")

    def reset(self) -> None:
        self.chain = [create_genesis_block(self.difficulty)]
        self.pending_transactions = []

    def to_dict(self) -> dict[str, Any]:
        return {
            "difficulty": self.difficulty,
            "chain": [block_to_dict(block) for block in self.chain],
            "pending_transactions": [
                transaction_to_dict(transaction)
                for transaction in self.pending_transactions
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Ledger":
        ledger = cls(difficulty=int(data.get("difficulty", 3)))
        chain_data = data.get("chain", [])
        ledger.chain = [block_from_dict(item) for item in chain_data]
        if not ledger.chain:
            ledger.chain = [create_genesis_block(ledger.difficulty)]
        ledger.pending_transactions = [
            transaction_from_dict(item)
            for item in data.get("pending_transactions", [])
        ]
        return ledger

