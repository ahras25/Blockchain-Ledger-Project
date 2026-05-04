import unittest

from blockchain.ledger import Ledger
from blockchain.transaction import create_transaction


class LedgerTests(unittest.TestCase):
    def test_adds_transaction(self):
        ledger = Ledger(difficulty=2)
        transaction = create_transaction("Alice", "Bob", 5, "test")

        ledger.add_transaction(transaction)

        self.assertEqual(len(ledger.pending_transactions), 1)

    def test_mines_pending_transactions(self):
        ledger = Ledger(difficulty=2)
        ledger.add_transaction(create_transaction("Alice", "Bob", 5, "test"))

        block = ledger.mine_pending_transactions()

        self.assertEqual(len(block.transactions), 1)
        self.assertTrue(block.hash.startswith("00"))

    def test_chain_height_increases(self):
        ledger = Ledger(difficulty=2)
        original_height = len(ledger.chain)
        ledger.add_transaction(create_transaction("Alice", "Bob", 5, "test"))

        ledger.mine_pending_transactions()

        self.assertEqual(len(ledger.chain), original_height + 1)

    def test_pending_pool_clears_after_mining(self):
        ledger = Ledger(difficulty=2)
        ledger.add_transaction(create_transaction("Alice", "Bob", 5, "test"))

        ledger.mine_pending_transactions()

        self.assertEqual(ledger.pending_transactions, [])

    def test_transaction_validation_rejects_invalid_amount(self):
        with self.assertRaises(ValueError):
            create_transaction("Alice", "Bob", 0, "invalid")


if __name__ == "__main__":
    unittest.main()

