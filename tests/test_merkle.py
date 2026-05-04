import unittest

from blockchain.merkle import (
    build_merkle_root,
    generate_merkle_proof,
    hash_pair,
    verify_merkle_proof,
)


class MerkleTests(unittest.TestCase):
    def test_builds_root_from_even_number_of_hashes(self):
        leaves = ["a" * 64, "b" * 64, "c" * 64, "d" * 64]
        expected = hash_pair(hash_pair(leaves[0], leaves[1]), hash_pair(leaves[2], leaves[3]))

        self.assertEqual(build_merkle_root(leaves), expected)

    def test_builds_root_from_odd_number_of_hashes(self):
        leaves = ["a" * 64, "b" * 64, "c" * 64]
        expected = hash_pair(hash_pair(leaves[0], leaves[1]), hash_pair(leaves[2], leaves[2]))

        self.assertEqual(build_merkle_root(leaves), expected)

    def test_verifies_generated_proof(self):
        leaves = ["a" * 64, "b" * 64, "c" * 64, "d" * 64]
        root = build_merkle_root(leaves)
        proof = generate_merkle_proof(leaves, leaves[2])

        self.assertTrue(verify_merkle_proof(leaves[2], proof, root))

    def test_rejects_invalid_proof(self):
        leaves = ["a" * 64, "b" * 64, "c" * 64, "d" * 64]
        proof = generate_merkle_proof(leaves, leaves[1])

        self.assertFalse(verify_merkle_proof(leaves[1], proof, "f" * 64))


if __name__ == "__main__":
    unittest.main()

