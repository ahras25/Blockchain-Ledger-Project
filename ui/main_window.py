"""Main Tkinter desktop interface for BlockForge Ledger Lab."""

from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from blockchain.ledger import Ledger
from blockchain.merkle import generate_merkle_proof, verify_merkle_proof
from blockchain.storage import export_ledger_json, load_ledger
from blockchain.transaction import (
    create_transaction,
    hash_transaction,
    transaction_to_dict,
)
from ui.styles import COLORS, configure_root, configure_ttk_style, create_text


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
EXPORTS_DIR = BASE_DIR / "exports"


class BlockForgeApp:
    def __init__(self, root: tk.Tk, ledger: Ledger) -> None:
        self.root = root
        self.ledger = ledger
        self.current_section = "Create Transaction"
        self.generated_proof: list[dict[str, str]] = []
        self.generated_target_hash = ""
        self.generated_merkle_root = ""

        configure_root(root)
        configure_ttk_style(root)
        self._build_shell()
        self.show_section(self.current_section)
        self.refresh_status()

    def _build_shell(self) -> None:
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        self.sidebar = ttk.Frame(self.root, style="Sidebar.TFrame", width=230)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        title = tk.Label(
            self.sidebar,
            text="BlockForge\nLedger Lab",
            bg="#0d1118",
            fg=COLORS["text"],
            justify="left",
            font=("Segoe UI", 18, "bold"),
        )
        title.pack(anchor="w", padx=18, pady=(20, 4))

        subtitle = tk.Label(
            self.sidebar,
            text="Local blockchain workstation",
            bg="#0d1118",
            fg=COLORS["muted"],
            justify="left",
            font=("Segoe UI", 9),
        )
        subtitle.pack(anchor="w", padx=18, pady=(0, 18))

        sections = [
            "Create Transaction",
            "Pending Pool",
            "Mine Block",
            "Chain Explorer",
            "Merkle Proof",
            "Validation",
            "Export / Import",
        ]
        self.nav_buttons: dict[str, ttk.Button] = {}
        for section in sections:
            button = ttk.Button(
                self.sidebar,
                text=section,
                style="Sidebar.TButton",
                command=lambda name=section: self.show_section(name),
            )
            button.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[section] = button

        self.main = ttk.Frame(self.root, style="Root.TFrame")
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.columnconfigure(0, weight=1)
        self.main.rowconfigure(1, weight=1)

        self.header_label = ttk.Label(
            self.main,
            text="",
            font=("Segoe UI", 18, "bold"),
        )
        self.header_label.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 8))

        self.content = ttk.Frame(self.main, style="Root.TFrame")
        self.content.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 14))
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

        self.status = ttk.Frame(self.root, style="Status.TFrame")
        self.status.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.status_labels: dict[str, tk.Label] = {}
        for key in ["height", "pending", "difficulty", "validity"]:
            label = tk.Label(
                self.status,
                text="",
                bg="#0b0e14",
                fg=COLORS["muted"],
                anchor="w",
                font=("Segoe UI", 9),
            )
            label.pack(side="left", padx=16, pady=7)
            self.status_labels[key] = label

    def show_section(self, name: str) -> None:
        self.current_section = name
        for child in self.content.winfo_children():
            child.destroy()

        self.header_label.configure(text=name)
        builders = {
            "Create Transaction": self._build_create_transaction,
            "Pending Pool": self._build_pending_pool,
            "Mine Block": self._build_mine_block,
            "Chain Explorer": self._build_chain_explorer,
            "Merkle Proof": self._build_merkle_proof,
            "Validation": self._build_validation,
            "Export / Import": self._build_export_import,
        }
        builders[name]()
        self.refresh_status()

    def refresh_status(self) -> None:
        report = self.ledger.validate_chain()
        self.status_labels["height"].configure(
            text=f"Chain height: {len(self.ledger.chain) - 1}"
        )
        self.status_labels["pending"].configure(
            text=f"Pending transactions: {len(self.ledger.pending_transactions)}"
        )
        self.status_labels["difficulty"].configure(
            text=f"Difficulty: {self.ledger.difficulty}"
        )
        self.status_labels["validity"].configure(
            text="Chain status: valid" if report["valid"] else "Chain status: invalid",
            fg=COLORS["success"] if report["valid"] else COLORS["danger"],
        )

    def _panel(self, parent: tk.Widget, title: str) -> ttk.LabelFrame:
        panel = ttk.LabelFrame(parent, text=title, style="Section.TLabelframe")
        panel.columnconfigure(0, weight=1)
        return panel

    def _build_create_transaction(self) -> None:
        frame = ttk.Frame(self.content, style="Root.TFrame")
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

        form = self._panel(frame, "Transaction form")
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.sender_var = tk.StringVar()
        self.recipient_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.memo_var = tk.StringVar()

        fields = [
            ("Sender", self.sender_var),
            ("Recipient", self.recipient_var),
            ("Amount", self.amount_var),
            ("Memo", self.memo_var),
        ]
        for row, (label_text, variable) in enumerate(fields):
            ttk.Label(form, text=label_text, style="Panel.TLabel").grid(
                row=row, column=0, sticky="w", padx=14, pady=(12 if row == 0 else 8, 4)
            )
            ttk.Entry(form, textvariable=variable).grid(
                row=row, column=1, sticky="ew", padx=14, pady=(12 if row == 0 else 8, 4)
            )
        form.columnconfigure(1, weight=1)

        actions = ttk.Frame(form, style="Panel.TFrame")
        actions.grid(row=4, column=0, columnspan=2, sticky="ew", padx=14, pady=14)
        ttk.Button(
            actions,
            text="Add to pending pool",
            style="Primary.TButton",
            command=self._add_transaction,
        ).pack(side="left")
        ttk.Button(actions, text="Clear form", command=self._clear_transaction_form).pack(
            side="left", padx=8
        )

        help_panel = self._panel(frame, "What this teaches")
        help_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        help_text = create_text(help_panel, height=13)
        help_text.pack(fill="both", expand=True, padx=12, pady=12)
        help_text.insert(
            "1.0",
            "A transaction is a signed-looking record for this simulator only.\n\n"
            "The tx_id is derived from sender, recipient, amount, memo, and timestamp "
            "using SHA-256. It becomes part of the Merkle tree when a block is mined.\n\n"
            "This lab does not connect to any real blockchain and cannot send funds.",
        )
        help_text.configure(state="disabled")

    def _clear_transaction_form(self) -> None:
        self.sender_var.set("")
        self.recipient_var.set("")
        self.amount_var.set("")
        self.memo_var.set("")

    def _add_transaction(self) -> None:
        try:
            transaction = create_transaction(
                self.sender_var.get(),
                self.recipient_var.get(),
                self.amount_var.get(),
                self.memo_var.get(),
            )
        except ValueError as error:
            messagebox.showwarning("Invalid transaction", str(error))
            return

        self.ledger.add_transaction(transaction)
        self._clear_transaction_form()
        self.refresh_status()
        messagebox.showinfo("Transaction added", "Transaction added to the pending pool.")

    def _build_pending_pool(self) -> None:
        frame = ttk.Frame(self.content, style="Root.TFrame")
        frame.grid(sticky="nsew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        columns = ("tx_id", "sender", "recipient", "amount", "memo")
        self.pending_tree = ttk.Treeview(frame, columns=columns, show="headings")
        headings = {
            "tx_id": "Transaction ID",
            "sender": "Sender",
            "recipient": "Recipient",
            "amount": "Amount",
            "memo": "Memo",
        }
        widths = {"tx_id": 250, "sender": 150, "recipient": 150, "amount": 90, "memo": 300}
        for column in columns:
            self.pending_tree.heading(column, text=headings[column])
            self.pending_tree.column(column, width=widths[column], anchor="w")
        self.pending_tree.grid(row=0, column=0, sticky="nsew")
        self._populate_pending_tree()

        actions = ttk.Frame(frame, style="Root.TFrame")
        actions.grid(row=1, column=0, sticky="ew", pady=12)
        ttk.Button(actions, text="Remove selected transaction", command=self._remove_pending).pack(
            side="left"
        )
        ttk.Button(actions, text="Clear pool", command=self._clear_pool).pack(
            side="left", padx=8
        )

    def _populate_pending_tree(self) -> None:
        for item in self.pending_tree.get_children():
            self.pending_tree.delete(item)
        for transaction in self.ledger.pending_transactions:
            self.pending_tree.insert(
                "",
                "end",
                iid=transaction.tx_id,
                values=(
                    transaction.tx_id[:18] + "...",
                    transaction.sender,
                    transaction.recipient,
                    f"{transaction.amount:.4f}",
                    transaction.memo,
                ),
            )

    def _remove_pending(self) -> None:
        selected = self.pending_tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Select a pending transaction first.")
            return
        self.ledger.remove_pending_transaction(selected[0])
        self._populate_pending_tree()
        self.refresh_status()

    def _clear_pool(self) -> None:
        if not self.ledger.pending_transactions:
            return
        if messagebox.askyesno("Clear pending pool", "Remove all pending transactions?"):
            self.ledger.clear_pending_transactions()
            self._populate_pending_tree()
            self.refresh_status()

    def _build_mine_block(self) -> None:
        frame = ttk.Frame(self.content, style="Root.TFrame")
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)

        summary = self._panel(frame, "Mining controls")
        summary.grid(row=0, column=0, sticky="ew")
        ttk.Label(
            summary,
            text=f"Difficulty: {self.ledger.difficulty} leading zeroes",
            style="Panel.TLabel",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(14, 4))
        ttk.Label(
            summary,
            text=f"Pending transaction count: {len(self.ledger.pending_transactions)}",
            style="Panel.TLabel",
        ).grid(row=1, column=0, sticky="w", padx=14, pady=4)
        ttk.Button(
            summary,
            text="Mine block",
            style="Primary.TButton",
            command=self._mine_block,
        ).grid(row=2, column=0, sticky="w", padx=14, pady=14)

        output_panel = self._panel(frame, "Mining output")
        output_panel.grid(row=1, column=0, sticky="nsew", pady=(14, 0))
        self.mine_output = create_text(output_panel, height=18)
        self.mine_output.pack(fill="both", expand=True, padx=12, pady=12)
        self.mine_output.insert(
            "1.0",
            "Mining output will appear here.\n\n"
            "Proof-of-work searches for a nonce that makes the block hash begin "
            f"with {self.ledger.difficulty} zeroes.",
        )
        self.mine_output.configure(state="disabled")

    def _mine_block(self) -> None:
        if not self.ledger.pending_transactions:
            confirmed = messagebox.askyesno(
                "Mine empty block",
                "The pending pool is empty. Mine an empty educational block anyway?",
            )
            if not confirmed:
                return

        start = perf_counter()
        block = self.ledger.mine_pending_transactions()
        duration = perf_counter() - start

        self.mine_output.configure(state="normal")
        self.mine_output.delete("1.0", "end")
        self.mine_output.insert(
            "1.0",
            f"New block mined\n"
            f"Index: {block.index}\n"
            f"Nonce: {block.nonce}\n"
            f"Hash: {block.hash}\n"
            f"Merkle root: {block.merkle_root}\n"
            f"Transactions: {len(block.transactions)}\n"
            f"Mining duration: {duration:.4f} seconds\n",
        )
        self.mine_output.configure(state="disabled")
        self.refresh_status()

    def _build_chain_explorer(self) -> None:
        frame = ttk.Frame(self.content, style="Root.TFrame")
        frame.grid(sticky="nsew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=3)
        frame.columnconfigure(1, weight=2)

        columns = ("index", "tx_count", "nonce", "hash", "previous_hash")
        self.block_tree = ttk.Treeview(frame, columns=columns, show="headings")
        headings = {
            "index": "Index",
            "tx_count": "Tx Count",
            "nonce": "Nonce",
            "hash": "Hash",
            "previous_hash": "Previous Hash",
        }
        widths = {"index": 70, "tx_count": 80, "nonce": 90, "hash": 250, "previous_hash": 250}
        for column in columns:
            self.block_tree.heading(column, text=headings[column])
            self.block_tree.column(column, width=widths[column], anchor="w")
        self.block_tree.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.block_tree.bind("<<TreeviewSelect>>", self._show_selected_block)

        details_panel = self._panel(frame, "Selected block details")
        details_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        details_panel.rowconfigure(0, weight=1)
        details_panel.columnconfigure(0, weight=1)
        self.block_details = create_text(details_panel, height=24)
        self.block_details.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

        self._populate_block_tree()
        if self.ledger.chain:
            first_id = str(self.ledger.chain[-1].index)
            self.block_tree.selection_set(first_id)
            self.block_tree.focus(first_id)
            self._write_block_details(self.ledger.chain[-1])

    def _populate_block_tree(self) -> None:
        for item in self.block_tree.get_children():
            self.block_tree.delete(item)
        for block in self.ledger.chain:
            self.block_tree.insert(
                "",
                "end",
                iid=str(block.index),
                values=(
                    block.index,
                    len(block.transactions),
                    block.nonce,
                    block.hash[:24] + "...",
                    block.previous_hash[:24] + "...",
                ),
            )

    def _show_selected_block(self, _event: object | None = None) -> None:
        selected = self.block_tree.selection()
        if not selected:
            return
        block = self.ledger.chain[int(selected[0])]
        self._write_block_details(block)

    def _write_block_details(self, block: object) -> None:
        self.block_details.configure(state="normal")
        self.block_details.delete("1.0", "end")
        self.block_details.insert("1.0", self._format_block_details(block))
        self.block_details.configure(state="disabled")

    def _format_block_details(self, block: object) -> str:
        block_data = {
            "index": block.index,
            "timestamp": block.timestamp,
            "previous_hash": block.previous_hash,
            "hash": block.hash,
            "nonce": block.nonce,
            "difficulty": block.difficulty,
            "merkle_root": block.merkle_root,
            "transaction_count": len(block.transactions),
            "transactions": [transaction_to_dict(tx) for tx in block.transactions],
        }
        return json.dumps(block_data, indent=2, sort_keys=True)

    def _build_merkle_proof(self) -> None:
        frame = ttk.Frame(self.content, style="Root.TFrame")
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        controls = self._panel(frame, "Proof controls")
        controls.grid(row=0, column=0, sticky="ew")
        controls.columnconfigure(1, weight=1)
        controls.columnconfigure(3, weight=1)

        ttk.Label(controls, text="Block", style="Panel.TLabel").grid(
            row=0, column=0, sticky="w", padx=12, pady=12
        )
        self.proof_block_var = tk.StringVar()
        block_values = [str(block.index) for block in self.ledger.chain]
        self.proof_block_combo = ttk.Combobox(
            controls, textvariable=self.proof_block_var, values=block_values, state="readonly"
        )
        self.proof_block_combo.grid(row=0, column=1, sticky="ew", padx=8, pady=12)
        self.proof_block_combo.bind("<<ComboboxSelected>>", self._refresh_proof_transactions)

        ttk.Label(controls, text="Transaction", style="Panel.TLabel").grid(
            row=0, column=2, sticky="w", padx=12, pady=12
        )
        self.proof_tx_var = tk.StringVar()
        self.proof_tx_combo = ttk.Combobox(
            controls, textvariable=self.proof_tx_var, state="readonly"
        )
        self.proof_tx_combo.grid(row=0, column=3, sticky="ew", padx=8, pady=12)

        ttk.Button(
            controls,
            text="Generate proof",
            style="Primary.TButton",
            command=self._generate_proof,
        ).grid(row=1, column=0, padx=12, pady=(0, 12), sticky="w")
        ttk.Button(controls, text="Verify proof", command=self._verify_proof).grid(
            row=1, column=1, padx=8, pady=(0, 12), sticky="w"
        )

        proof_panel = self._panel(frame, "Proof steps")
        proof_panel.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        proof_panel.rowconfigure(0, weight=1)
        proof_panel.columnconfigure(0, weight=1)
        self.proof_text = create_text(proof_panel, height=24)
        self.proof_text.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

        if block_values:
            self.proof_block_var.set(block_values[-1])
            self._refresh_proof_transactions()

    def _refresh_proof_transactions(self, _event: object | None = None) -> None:
        block_index_text = self.proof_block_var.get()
        if not block_index_text:
            return
        block = self.ledger.chain[int(block_index_text)]
        values = [
            f"{index}: {transaction.tx_id[:18]}..."
            for index, transaction in enumerate(block.transactions)
        ]
        self.proof_tx_combo.configure(values=values)
        self.proof_tx_var.set(values[0] if values else "")

    def _selected_proof_transaction(self) -> tuple[object, object] | None:
        if not self.proof_block_var.get() or not self.proof_tx_var.get():
            messagebox.showwarning("No transaction", "Select a block with a transaction first.")
            return None
        block = self.ledger.chain[int(self.proof_block_var.get())]
        tx_index = int(self.proof_tx_var.get().split(":", 1)[0])
        return block, block.transactions[tx_index]

    def _generate_proof(self) -> None:
        selection = self._selected_proof_transaction()
        if selection is None:
            return
        block, transaction = selection
        transaction_hashes = [hash_transaction(tx) for tx in block.transactions]
        target_hash = hash_transaction(transaction)
        proof = generate_merkle_proof(transaction_hashes, target_hash)

        self.generated_proof = proof
        self.generated_target_hash = target_hash
        self.generated_merkle_root = block.merkle_root

        self.proof_text.configure(state="normal")
        self.proof_text.delete("1.0", "end")
        self.proof_text.insert(
            "1.0",
            json.dumps(
                {
                    "block_index": block.index,
                    "transaction_id": transaction.tx_id,
                    "target_hash": target_hash,
                    "merkle_root": block.merkle_root,
                    "proof": proof,
                },
                indent=2,
            ),
        )
        self.proof_text.configure(state="disabled")

    def _verify_proof(self) -> None:
        if not self.generated_proof:
            messagebox.showwarning("No proof", "Generate a proof before verifying it.")
            return
        valid = verify_merkle_proof(
            self.generated_target_hash,
            self.generated_proof,
            self.generated_merkle_root,
        )
        messagebox.showinfo(
            "Proof verification",
            "Merkle proof is valid." if valid else "Merkle proof is invalid.",
        )

    def _build_validation(self) -> None:
        frame = ttk.Frame(self.content, style="Root.TFrame")
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(1, weight=1)

        controls = self._panel(frame, "Validation controls")
        controls.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Button(
            controls,
            text="Validate full chain",
            style="Primary.TButton",
            command=self._run_validation,
        ).pack(side="left", padx=12, pady=12)

        tamper = self._panel(frame, "Tamper simulation")
        tamper.grid(row=1, column=0, sticky="nsew", padx=(0, 10), pady=(12, 0))
        tamper.columnconfigure(1, weight=1)

        block_values = [str(block.index) for block in self.ledger.chain if block.index > 0]
        self.tamper_block_var = tk.StringVar(value=block_values[-1] if block_values else "")
        self.tamper_field_var = tk.StringVar(value="change first transaction amount")
        self.tamper_value_var = tk.StringVar(value="9999")

        ttk.Label(tamper, text="Block", style="Panel.TLabel").grid(
            row=0, column=0, sticky="w", padx=12, pady=12
        )
        ttk.Combobox(
            tamper,
            textvariable=self.tamper_block_var,
            values=block_values,
            state="readonly",
        ).grid(row=0, column=1, sticky="ew", padx=12, pady=12)

        ttk.Label(tamper, text="Tampering option", style="Panel.TLabel").grid(
            row=1, column=0, sticky="w", padx=12, pady=8
        )
        ttk.Combobox(
            tamper,
            textvariable=self.tamper_field_var,
            values=[
                "change previous_hash",
                "change first transaction amount",
                "change nonce",
            ],
            state="readonly",
        ).grid(row=1, column=1, sticky="ew", padx=12, pady=8)

        ttk.Label(tamper, text="New value", style="Panel.TLabel").grid(
            row=2, column=0, sticky="w", padx=12, pady=8
        )
        ttk.Entry(tamper, textvariable=self.tamper_value_var).grid(
            row=2, column=1, sticky="ew", padx=12, pady=8
        )
        ttk.Button(tamper, text="Tamper selected block", command=self._tamper_selected_block).grid(
            row=3, column=0, columnspan=2, sticky="w", padx=12, pady=14
        )

        result_panel = self._panel(frame, "Validation report")
        result_panel.grid(row=1, column=1, sticky="nsew", padx=(10, 0), pady=(12, 0))
        result_panel.rowconfigure(0, weight=1)
        result_panel.columnconfigure(0, weight=1)
        self.validation_text = create_text(result_panel, height=22)
        self.validation_text.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        self._run_validation()

    def _run_validation(self) -> None:
        report = self.ledger.validate_chain()
        text = "VALID CHAIN\n" if report["valid"] else "INVALID CHAIN\n"
        if report["issues"]:
            text += "\n".join(f"- {issue}" for issue in report["issues"])
        else:
            text += "- All block hashes, links, proof-of-work targets, and Merkle roots are valid."

        self.validation_text.configure(state="normal")
        self.validation_text.delete("1.0", "end")
        self.validation_text.insert("1.0", text)
        self.validation_text.configure(state="disabled")
        self.refresh_status()

    def _tamper_selected_block(self) -> None:
        if not self.tamper_block_var.get():
            messagebox.showwarning("No block", "Mine or load a non-genesis block first.")
            return

        field_map = {
            "change previous_hash": "previous_hash",
            "change first transaction amount": "first_transaction_amount",
            "change nonce": "nonce",
        }
        try:
            self.ledger.tamper_block(
                int(self.tamper_block_var.get()),
                field_map[self.tamper_field_var.get()],
                self.tamper_value_var.get(),
            )
        except ValueError as error:
            messagebox.showwarning("Tamper failed", str(error))
            return

        self._run_validation()
        messagebox.showinfo(
            "Block tampered",
            "The selected block was changed. Validation should now report a failure.",
        )

    def _build_export_import(self) -> None:
        frame = ttk.Frame(self.content, style="Root.TFrame")
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(1, weight=1)

        actions = self._panel(frame, "Ledger actions")
        actions.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Button(actions, text="Export current ledger to JSON", command=self._export_as).pack(
            side="left", padx=12, pady=12
        )
        ttk.Button(actions, text="Save to exports folder", command=self._save_to_exports).pack(
            side="left", padx=6, pady=12
        )
        ttk.Button(actions, text="Load sample ledger", command=self._load_sample).pack(
            side="left", padx=6, pady=12
        )
        ttk.Button(actions, text="Reset ledger", command=self._reset_ledger).pack(
            side="left", padx=6, pady=12
        )

        preview_panel = self._panel(frame, "Current ledger JSON preview")
        preview_panel.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(12, 0))
        preview_panel.rowconfigure(0, weight=1)
        preview_panel.columnconfigure(0, weight=1)
        self.export_preview = create_text(preview_panel, height=26)
        self.export_preview.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        self._refresh_export_preview()

    def _refresh_export_preview(self) -> None:
        self.export_preview.configure(state="normal")
        self.export_preview.delete("1.0", "end")
        self.export_preview.insert(
            "1.0",
            json.dumps(self.ledger.to_dict(), indent=2, sort_keys=True),
        )
        self.export_preview.configure(state="disabled")

    def _export_as(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Export ledger",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile="blockforge-ledger.json",
        )
        if not path:
            return
        export_ledger_json(path, self.ledger)
        messagebox.showinfo("Export complete", f"Ledger exported to:\n{path}")

    def _save_to_exports(self) -> None:
        EXPORTS_DIR.mkdir(exist_ok=True)
        path = EXPORTS_DIR / "blockforge-ledger-export.json"
        export_ledger_json(path, self.ledger)
        messagebox.showinfo("Saved", f"Ledger saved to:\n{path}")

    def _load_sample(self) -> None:
        sample_path = DATA_DIR / "sample_ledger.json"
        try:
            self.ledger = load_ledger(sample_path)
        except Exception as error:
            messagebox.showerror("Load failed", f"Could not load sample ledger:\n{error}")
            return
        messagebox.showinfo("Sample loaded", "Sample ledger loaded.")
        self.show_section(self.current_section)

    def _reset_ledger(self) -> None:
        if not messagebox.askyesno("Reset ledger", "Reset to a fresh genesis block?"):
            return
        self.ledger.reset()
        self.show_section(self.current_section)


def launch_app(ledger: Ledger | None = None) -> None:
    root = tk.Tk()
    BlockForgeApp(root, ledger or Ledger())
    root.mainloop()

