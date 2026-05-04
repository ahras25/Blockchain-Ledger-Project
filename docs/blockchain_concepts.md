# Blockchain Concepts

## Transactions

A transaction records a sender, recipient, amount, memo, timestamp, and transaction ID. In this simulator, transaction IDs are derived from transaction content with SHA-256.

## Blocks

A block groups transactions and stores metadata:

- index
- timestamp
- previous hash
- nonce
- difficulty
- Merkle root
- current block hash

## Previous Hash

Each mined block stores the hash of the block before it. This creates a linked chain. If an earlier block changes, its hash changes, and every later block link becomes suspicious.

## Chain Immutability

Blockchains are considered tamper-evident because changing stored data changes the hash. This simulator shows that behavior by letting the learner alter a block and then run validation.

## Nonce

The nonce is a number changed during mining. The miner keeps trying nonce values until the block hash satisfies the difficulty target.

## Difficulty

Difficulty is the number of leading zeroes required at the start of the block hash. The default difficulty is 3 so mining remains fast on a normal computer.

## Tamper Detection

Validation checks:

- stored block hash matches a recalculated hash
- proof-of-work target is still satisfied
- previous hash links are correct
- Merkle root still matches the block transactions

If any of these checks fail, the chain is reported as invalid.

