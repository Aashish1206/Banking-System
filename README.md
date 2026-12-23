# Ledger Bank — Python Desktop Banking System

A clean, persistent desktop banking application built strictly with Python's standard library (`tkinter`, `json`, `os`, `datetime`) — zero external dependencies.

This project upgrades the classic 1st-year OOP `BankAccount` simulation with sequential account creation, PIN authentication, fund transfers, timestamped transaction history, immediate JSON persistence, and a minimalist card-style desktop UI.

## Features

- **Account Creation & Authentication**
  - Segmented **Login** and **Create Account** tabs with inline validation banners.
  - Automatically assigns sequential account numbers starting from `1001`.
  - 4-digit numeric PIN authentication with show/hide toggle.
- **Dashboard**
  - Header displaying account holder name, account number, and **Logout**.
  - Prominent **Current Balance** card with **Total In** and **Total Out** summaries.
  - **Deposit**: Add funds with quick preset buttons (`+$50`, `+$100`, `+$250`, `+$500`).
  - **Withdraw**: Validates positive amounts and sufficient available balance.
  - **Transfer**: Moves funds between accounts while verifying recipient existence and blocking self-transfers.
  - **Transaction History**: Scrollable table showing timestamp, type, details, signed amount, and balance after each transaction (newest first).
- **Persistence & Safety**
  - Saves every account change immediately and atomically to `bank_data.json`.
  - Gracefully initializes fresh state when `bank_data.json` does not exist on first launch.
  - Handles non-numeric inputs, zero/negative amounts, extra decimals, and wrong PINs cleanly inline.

## Requirements

- Python 3.10+ with `tkinter` included (standard on Windows and macOS installers).
- No `pip install` packages required.

## How to Run

```bash
python main.py
```

## Project Structure

```text
Banking-system/
├── bank_core.py   # BankAccount and BankSystem classes, validation, JSON persistence
├── gui.py         # Modern-minimalist tkinter desktop UI
├── main.py        # Application entry point
├── .gitignore     # Ignores bank_data.json, __pycache__/, and .DS_Store
└── README.md      # Project documentation
```
