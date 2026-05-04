# Proof Of Work

Proof-of-work is a mining process where a block must satisfy a hash target before it is accepted.

In BlockForge Ledger Lab, the target is simple:

```text
block hash must start with N zeroes
```

`N` is the difficulty value. With the default difficulty of 3, a valid block hash must begin with:

```text
000
```

## Mining Loop

The simulator:

1. Builds a candidate block.
2. Calculates its SHA-256 hash.
3. Checks whether the hash starts with the required number of zeroes.
4. If not, increments the nonce.
5. Repeats until the target is met.

## Why The Nonce Matters

The nonce gives the miner a field it can change without changing the transaction list. Each nonce value creates a different block hash.

## Educational Scope

This proof-of-work implementation is intentionally small and local. It is designed for learning, not for real mining or production consensus.

