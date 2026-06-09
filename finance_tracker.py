import csv
from datetime import datetime
import os
import sqlite3

DB_NAME = "finance_tracker.db"


def init_db():
    """Initialize the SQLite database and tables."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL
        )
    """
    )
    conn.commit()
    conn.close()


def add_entry():
    """Add a new income or expense entry."""
    print("\n--- Add Transaction ---")
    type_choice = ""
    while type_choice not in ["1", "2"]:
        type_choice = input("Enter 1 for Income, 2 for Expense: ")
    trans_type = "Income" if type_choice == "1" else "Expense"

    date_str = input(
        f"Enter date (YYYY-MM-DD) or press Enter for today: [{datetime.now().strftime('%Y-%m-%d')}]: "
    )
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    category = input("Enter category (e.g., Salary, Food, Rent): ").strip()
    amount = 0.0
    while amount <= 0:
        try:
            amount = float(input("Enter amount: "))
            if amount <= 0:
                print("Amount must be greater than 0.")
        except ValueError:
            print("Invalid amount. Please enter a number.")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (date, type, category, amount) VALUES (?, ?, ?, ?)",
        (date_str, trans_type, category, amount),
    )
    conn.commit()
    conn.close()
    print("Transaction added successfully!")


def generate_summary():
    """Display and return total income, expense, and net savings."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Total Income and Expense
    cursor.execute(
        "SELECT type, SUM(amount) FROM transactions GROUP BY type"
    )
    totals = cursor.fetchall()
    income = 0.0
    expense = 0.0
    for row in totals:
        if row[0] == "Income":
            income = row[1]
        elif row[0] == "Expense":
            expense = row[1]

    # Category breakdown
    cursor.execute(
        "SELECT type, category, SUM(amount) FROM transactions GROUP BY type, category"
    )
    breakdown = cursor.fetchall()

    conn.close()

    print("\n--- Summary ---")
    print(f"Total Income:  ${income:.2f}")
    print(f"Total Expense: ${expense:.2f}")
    print(f"Net Savings:   ${income - expense:.2f}")

    print("\nCategory Breakdown:")
    for row in breakdown:
        print(f"{row[0]} - {row[1]}: ${row[2]:.2f}")

    return breakdown


def export_to_csv():
    """Export the transaction history and summary to CSV."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT date, type, category, amount FROM transactions")
    data = cursor.fetchall()

    filename = "finance_export.csv"
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Date", "Type", "Category", "Amount"])
        writer.writerows(data)

    print(f"\nExported {len(data)} rows to {os.path.abspath(filename)}")


def main():
    init_db()
    while True:
        print("\n=============================")
        print("    PERSONAL FINANCE CLI     ")
        print("=============================")
        print("1. Add Transaction")
        print("2. View Monthly Summary")
        print("3. Export to Excel/CSV")
        print("4. Exit")
        choice = input("Choose an option (1-4): ")

        if choice == "1":
            add_entry()
        elif choice == "2":
            generate_summary()
        elif choice == "3":
            export_to_csv()
        elif choice == "4":
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
