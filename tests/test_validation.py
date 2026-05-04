import unittest

from blockchain.ledger import Ledger
from blockchain.transaction import create_transaction
from blockchain.validation import validate_full_chain


def mined_ledger() -> Ledger:
    ledger = Ledger(difficulty=2)
    ledger.add_transaction(create_transaction("Alice", "Bob", 10, "first"))
    ledger.mine_pending_transactions()
    ledger.add_transaction(create_transaction("Cora", "Dion", 4, "second"))
    ledger.mine_pending_transactions()
    return ledger


class ValidationTests(unittest.TestCase):
    def test_valid_chain_passes(self):
        ledger = mined_ledger()
        report = validate_full_chain(ledger.chain)

        self.assertTrue(report["valid"])
        self.assertEqual(report["issues"], [])

    def test_tampered_block_fails(self):
        ledger = mined_ledger()
        ledger.tamper_block(1, "first_transaction_amount", 999)
        report = ledger.validate_chain()

        self.assertFalse(report["valid"])

    def test_wrong_previous_hash_fails(self):
        ledger = mined_ledger()
        ledger.chain[2].previous_hash = "x" * 64
        report = ledger.validate_chain()

        self.assertFalse(report["valid"])
        self.assertTrue(any("previous_hash" in issue for issue in report["issues"]))

    def test_wrong_merkle_root_fails(self):
        ledger = mined_ledger()
        ledger.chain[1].merkle_root = "z" * 64
        report = ledger.validate_chain()

        self.assertFalse(report["valid"])
        self.assertTrue(any("Merkle root" in issue for issue in report["issues"]))


if __name__ == "__main__":
    unittest.main()

