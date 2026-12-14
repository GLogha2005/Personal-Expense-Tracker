
from sqlalchemy.orm import Session
from sqlalchemy import select
from decimal import Decimal

from database import engine
from models import Transaction

def validate_transaction(
    amount,
    category,
    transaction_type,
    transaction_date
):

    if amount is None or amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if not category or not category.strip():
        raise ValueError("Category cannot be empty.")

    if transaction_type not in ["Income", "Expense"]:
        raise ValueError("Invalid transaction type.")

    if transaction_date is None:
        raise ValueError("Transaction date is required.")

    return True

# ==================================
# 1. CREATE - Add a transaction
# ==================================

def add_transaction(
    amount,
    category,
    transaction_type,
    description,
    transaction_date
):

    validate_transaction(
        amount,
        category,
        transaction_type,
        transaction_date
    )

    with Session(engine) as session:

        new_transaction = Transaction(
            amount=Decimal(str(amount)),
            category=category.strip(),
            transaction_type=transaction_type,
            description=description,
            transaction_date=transaction_date
        )

        session.add(new_transaction)
        session.commit()
        session.refresh(new_transaction)

        return new_transaction.transaction_id

# ==================================
# 2. READ - View all transactions
# ==================================

def view_transactions():

    with Session(engine) as session:

        statement = select(Transaction).order_by(
            Transaction.transaction_date.desc()
        )

        transactions = session.scalars(statement).all()

        return transactions


# ==================================
# 3. READ - View transaction by ID
# ==================================

def get_transaction(transaction_id):

    with Session(engine) as session:

        transaction = session.get(Transaction, transaction_id)

        return transaction


# ==================================
# 4. UPDATE - Modify a transaction
# ==================================

def update_transaction(
    transaction_id,
    amount,
    category,
    transaction_type,
    description,
    transaction_date
):

    validate_transaction(
        amount,
        category,
        transaction_type,
        transaction_date
    )

    with Session(engine) as session:

        transaction = session.get(
            Transaction,
            transaction_id
        )

        if transaction is None:
            return False

        transaction.amount = Decimal(str(amount))
        transaction.category = category.strip()
        transaction.transaction_type = transaction_type
        transaction.description = description
        transaction.transaction_date = transaction_date

        session.commit()

        return True


# ==================================
# 5. DELETE - Remove a transaction
# ==================================

def delete_transaction(transaction_id):

    with Session(engine) as session:

        transaction = session.get(
            Transaction,
            transaction_id
        )

        if transaction is None:
            return False

        session.delete(transaction)
        session.commit()

        return True
