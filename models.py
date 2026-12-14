
from sqlalchemy import Column, Integer, String, Numeric, Date, CheckConstraint
from database import Base, engine


class Transaction(Base):

    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, autoincrement=True)

    amount = Column(Numeric(10, 2), nullable=False)

    category = Column(String(50), nullable=False)

    transaction_type = Column(String(10), nullable=False)

    description = Column(String(255))

    transaction_date = Column(Date, nullable=False)

    __table_args__ = (
        CheckConstraint("amount > 0", name="check_positive_amount"),
        CheckConstraint(
            "transaction_type IN ('Income', 'Expense')",
            name="check_transaction_type"
        ),
    )


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Transactions table created successfully!")
