# Merkle Trees

Merkle trees summarize many transaction hashes into one root hash.

## Merkle Root

The simulator hashes transactions into leaf hashes. It then hashes pairs of leaves together until one hash remains. That final hash is the Merkle root stored in the block.

If a level has an odd number of hashes, the last hash is duplicated so every hash can be paired.

## Proof Generation

A Merkle proof contains the sibling hashes needed to rebuild the path from a transaction hash to the Merkle root. Each proof step records:

- sibling hash
- sibling position: left or right

## Proof Verification

To verify a proof:

1. Start with the target transaction hash.
2. Combine it with each sibling hash in the correct order.
3. Hash each pair.
4. Compare the final result to the block's Merkle root.

If the result matches the Merkle root, the transaction is proven to belong to that block's transaction set.

## Why Merkle Trees Are Useful

Merkle trees let systems prove that a transaction is included in a block without sending every transaction in the block. They are compact, deterministic, and tamper-evident.

