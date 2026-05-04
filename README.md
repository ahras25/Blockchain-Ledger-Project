# BlockForge Ledger Lab

BlockForge Ledger Lab is a local desktop application that demonstrates core blockchain concepts through an interactive ledger simulator. It uses a Tkinter workstation interface so learners can create transactions, mine blocks, inspect hashes, generate Merkle proofs, simulate tampering, and validate the chain.

## Who It Is For

- Python learners exploring clean application architecture
- Students learning blockchain fundamentals
- Reviewers looking for a practical desktop portfolio project
- Developers who want a standard-library-only blockchain simulator

## Blockchain Concepts Demonstrated

- Transactions and transaction hashes
- Blocks and block headers
- Previous hash links
- SHA-256 hashing
- Proof-of-work mining
- Nonce search
- Difficulty target
- Merkle root calculation
- Merkle proof generation and verification
- Chain validation and tamper detection
- JSON persistence

## Features

- Create local educational transactions
- Add transactions to a pending pool
- Mine pending transactions into a new block
- Explore all blocks in a desktop table
- Inspect block metadata and transactions
- Generate and verify Merkle proofs
- Validate the full blockchain
- Simulate tampering with previous hash, nonce, or transaction amount
- See validation fail after tampering
- Reset the ledger
- Export the ledger as JSON
- Load a mined sample ledger

## Safety Note

This is an educational local simulator. It does not connect to real blockchains, cannot send cryptocurrency, does not handle real private keys, and does not integrate with wallets.

## How To Run

From the project folder:

```bash
python app.py
```

## How To Test

From the project folder:

```bash
python -m unittest discover tests
```

## Screenshots

Run the app, open each workstation section, and capture screenshots of the transaction form, chain explorer, Merkle proof view, and validation failure state. Save images in your repository documentation or GitHub README assets as desired.

## Project Structure

```text
blockforge-ledger-lab/
  README.md
  app.py
  blockchain/
    __init__.py
    block.py
    transaction.py
    ledger.py
    merkle.py
    validation.py
    storage.py
  ui/
    __init__.py
    main_window.py
    styles.py
  data/
    sample_ledger.json
  exports/
    .gitkeep
  tests/
    test_block.py
    test_merkle.py
    test_ledger.py
    test_validation.py
  docs/
    blockchain_concepts.md
    proof_of_work.md
    merkle_trees.md
  .gitignore
```

## No External Dependencies

BlockForge Ledger Lab uses only the Python standard library. There are no pip packages, no web frameworks, no browser UI, and no network calls.

