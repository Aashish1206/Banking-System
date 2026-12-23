"""Core banking models and JSON persistence layer.

Uses only Python's standard library (json, os, datetime).
Designed to be clean, modular, and easy to read.
"""

from datetime import datetime
import json
import os


DEFAULT_DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "bank_data.json"
)
STARTING_ACCOUNT_NUMBER = 1001


def _validate_amount(amount) -> float:
    """Validate and normalize a monetary amount to a positive float (max 2 decimals)."""
    raw = str(amount).strip() if not isinstance(amount, (int, float)) else str(amount)
    if not raw:
        raise ValueError("Please enter an amount.")

    # Allow users to type commas like 1,000.50
    cleaned = raw.replace(",", "").lstrip("$")
    if not cleaned:
        raise ValueError("Please enter a valid numeric amount.")

    try:
        value = float(cleaned)
    except ValueError as exc:
        raise ValueError("Amount must be a valid number.") from exc

    # Guard against NaN and infinity without importing math
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("Amount must be a finite number.")

    if value <= 0:
        raise ValueError("Amount must be greater than zero.")

    # Check decimal precision using the original string representation when plain
    if "." in cleaned and "e" not in cleaned.lower():
        decimals = cleaned.split(".", 1)[1]
        if len(decimals) > 2:
            raise ValueError("Amount can have at most 2 decimal places.")

    return round(value, 2)


def _validate_pin(pin: str) -> str:
    """Ensure a PIN is strictly 4 numeric digits."""
    pin_str = str(pin).strip()
    if len(pin_str) != 4 or not pin_str.isdigit():
        raise ValueError("PIN must be exactly 4 digits.")
    return pin_str


def _validate_account_number(account_number: str) -> str:
    """Normalize and validate an account number string."""
    acct = str(account_number).strip()
    if not acct or not acct.isdigit():
        raise ValueError("Account number must contain only digits.")
    return acct


class BankAccount:
    """Represents a single bank account with balance and transaction history."""

    def __init__(
        self,
        account_number: str,
        full_name: str,
        pin: str,
        balance: float = 0.0,
        transactions: list | None = None,
    ):
        self.account_number = str(account_number)
        self.full_name = full_name.strip()
        # Note: Kept as a plain 4-digit string for beginner readability in this demo.
        # Production systems should always store salted cryptographic password hashes.
        self.pin = str(pin)
        self.balance = round(float(balance), 2)
        self.transactions: list[dict] = list(transactions) if transactions else []

    def verify_pin(self, pin: str) -> bool:
        """Return True if the provided PIN matches this account's PIN."""
        return str(pin).strip() == self.pin

    def _record_transaction(
        self, tx_type: str, amount: float, note: str = ""
    ) -> dict:
        """Append a timestamped transaction entry and return it."""
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": tx_type,
            "amount": round(float(amount), 2),
            "balance_after": self.balance,
            "note": note,
        }
        self.transactions.append(entry)
        return entry

    def deposit(self, amount, note: str = "", tx_type: str = "Deposit") -> dict:
        """Add a validated positive amount to the account balance."""
        value = _validate_amount(amount)
        self.balance = round(self.balance + value, 2)
        return self._record_transaction(tx_type, value, note)

    def withdraw(self, amount, note: str = "", tx_type: str = "Withdraw") -> dict:
        """Subtract a validated positive amount if sufficient funds exist."""
        value = _validate_amount(amount)
        if value > self.balance:
            raise ValueError(
                f"Insufficient balance. Available: ${self.balance:,.2f}."
            )
        self.balance = round(self.balance - value, 2)
        return self._record_transaction(tx_type, value, note)

    def get_transactions(self, newest_first: bool = True) -> list[dict]:
        """Return a copy of the transaction history."""
        if newest_first:
            return list(reversed(self.transactions))
        return list(self.transactions)

    def get_totals(self) -> tuple[float, float]:
        """Return (total_in, total_out) across all recorded transactions."""
        total_in = 0.0
        total_out = 0.0
        for tx in self.transactions:
            tx_type = tx.get("type", "")
            amount = float(tx.get("amount", 0.0))
            if tx_type in ("Deposit", "Transfer In"):
                total_in += amount
            else:
                total_out += amount
        return round(total_in, 2), round(total_out, 2)

    def to_dict(self) -> dict:
        """Serialize this account to a JSON-compatible dictionary."""
        return {
            "account_number": self.account_number,
            "full_name": self.full_name,
            "pin": self.pin,
            "balance": self.balance,
            "transactions": self.transactions,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BankAccount":
        """Deserialize a BankAccount from a dictionary."""
        return cls(
            account_number=data["account_number"],
            full_name=data["full_name"],
            pin=data["pin"],
            balance=data.get("balance", 0.0),
            transactions=data.get("transactions", []),
        )


class BankSystem:
    """Manages multiple bank accounts and handles immediate JSON persistence."""

    def __init__(self, data_file: str = DEFAULT_DATA_FILE):
        self.data_file = data_file
        self.next_account_number: int = STARTING_ACCOUNT_NUMBER
        self.accounts: dict[str, BankAccount] = {}
        self.load_data()

    def load_data(self) -> None:
        """Load accounts from JSON storage, initializing empty state if missing."""
        if not os.path.exists(self.data_file):
            self.next_account_number = STARTING_ACCOUNT_NUMBER
            self.accounts = {}
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as file:
                content = file.read().strip()
            if not content:
                self.next_account_number = STARTING_ACCOUNT_NUMBER
                self.accounts = {}
                return
            data = json.loads(content)
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(
                f"Could not read data file '{os.path.basename(self.data_file)}': {exc}"
            ) from exc

        raw_accounts = data.get("accounts", {})
        self.accounts = {
            acct_num: BankAccount.from_dict(acct_data)
            for acct_num, acct_data in raw_accounts.items()
        }

        stored_next = int(data.get("next_account_number", STARTING_ACCOUNT_NUMBER))
        highest_existing = max(
            (int(num) for num in self.accounts if num.isdigit()),
            default=STARTING_ACCOUNT_NUMBER - 1,
        )
        self.next_account_number = max(
            stored_next, highest_existing + 1, STARTING_ACCOUNT_NUMBER
        )

    def save_data(self) -> None:
        """Persist all account data atomically to the JSON file."""
        payload = {
            "next_account_number": self.next_account_number,
            "accounts": {
                acct_num: account.to_dict()
                for acct_num, account in self.accounts.items()
            },
        }
        directory = os.path.dirname(os.path.abspath(self.data_file))
        os.makedirs(directory, exist_ok=True)
        temp_path = f"{self.data_file}.tmp"
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
        os.replace(temp_path, self.data_file)

    def create_account(self, full_name: str, pin: str) -> BankAccount:
        """Create a new account with the next sequential account number."""
        cleaned_name = " ".join(str(full_name).split())
        if not cleaned_name:
            raise ValueError("Please enter your full name.")
        if len(cleaned_name) < 2:
            raise ValueError("Full name must be at least 2 characters.")

        validated_pin = _validate_pin(pin)
        account_number = str(self.next_account_number)
        account = BankAccount(
            account_number=account_number,
            full_name=cleaned_name,
            pin=validated_pin,
            balance=0.0,
        )
        self.accounts[account_number] = account
        self.next_account_number += 1
        self.save_data()
        return account

    def get_account(self, account_number: str) -> BankAccount | None:
        """Return an account by number, or None if not found."""
        return self.accounts.get(str(account_number).strip())

    def login(self, account_number: str, pin: str) -> BankAccount:
        """Authenticate an account by account number and 4-digit PIN."""
        acct_num = _validate_account_number(account_number)
        validated_pin = _validate_pin(pin)

        account = self.accounts.get(acct_num)
        if account is None:
            raise ValueError(f"Account #{acct_num} was not found.")
        if not account.verify_pin(validated_pin):
            raise ValueError("Incorrect PIN. Please try again.")
        return account

    def deposit(self, account_number: str, amount) -> BankAccount:
        """Deposit funds into an account and persist immediately."""
        account = self._require_account(account_number)
        account.deposit(amount, note="Cash deposit", tx_type="Deposit")
        self.save_data()
        return account

    def withdraw(self, account_number: str, amount) -> BankAccount:
        """Withdraw funds from an account and persist immediately."""
        account = self._require_account(account_number)
        account.withdraw(amount, note="Cash withdrawal", tx_type="Withdraw")
        self.save_data()
        return account

    def transfer(
        self, sender_number: str, recipient_number: str, amount
    ) -> tuple[BankAccount, BankAccount]:
        """Transfer funds between two distinct accounts and persist immediately."""
        sender = self._require_account(sender_number)
        recipient_num = _validate_account_number(recipient_number)

        if recipient_num == sender.account_number:
            raise ValueError("You cannot transfer funds to your own account.")

        recipient = self.accounts.get(recipient_num)
        if recipient is None:
            raise ValueError(f"Recipient account #{recipient_num} does not exist.")

        # Validate amount once before mutating either account
        validated_amount = _validate_amount(amount)
        sender.withdraw(
            validated_amount,
            note=f"To {recipient.full_name} (#{recipient.account_number})",
            tx_type="Transfer Out",
        )
        recipient.deposit(
            validated_amount,
            note=f"From {sender.full_name} (#{sender.account_number})",
            tx_type="Transfer In",
        )
        self.save_data()
        return sender, recipient

    def _require_account(self, account_number: str) -> BankAccount:
        """Look up an account by number or raise a ValueError."""
        acct_num = _validate_account_number(account_number)
        account = self.accounts.get(acct_num)
        if account is None:
            raise ValueError(f"Account #{acct_num} was not found.")
        return account
