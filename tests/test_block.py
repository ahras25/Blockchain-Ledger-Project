import unittest

from blockchain.block import (
    calculate_block_hash,
    create_block,
    create_genesis_block,
    mine_block,
)
from blockchain.transaction import create_transaction


class BlockTests(unittest.TestCase):
    def test_creates_genesis_block(self):
        block = create_genesis_block(difficulty=2)

        self.assertEqual(block.index, 0)
        self.assertEqual(block.previous_hash, "0" * 64)
        self.assertTrue(block.hash.startswith("00"))

    def test_mines_block_with_expected_difficulty(self):
        transaction = create_transaction("Alice", "Bob", 12.5, "training payment")
        block = create_block(1, [transaction], "a" * 64, difficulty=2)
        mined = mine_block(block)

        self.assertTrue(mined.hash.startswith("00"))
        self.assertGreaterEqual(mined.nonce, 0)

    def test_recalculated_hash_matches_stored_hash(self):
        transaction = create_transaction("Alice", "Bob", 1, "memo")
        block = mine_block(create_block(1, [transaction], "b" * 64, difficulty=2))

        self.assertEqual(block.hash, calculate_block_hash(block))


if __name__ == "__main__":
    unittest.main()

