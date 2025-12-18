from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class Transaction:
    date: datetime
    description: str
    amount: float
    
    def __str__(self) -> str:
        return f"{self.date.strftime('%Y-%m-%d')} | {self.description} | ${self.amount:.2f}"


@dataclass
class Statement:
    statement_date: datetime
    due_date: datetime
    total_amount_due: float
    minimum_payment: float
    transactions: List[Transaction]
    
    issuer: Optional[str] = None
    account_number: Optional[str] = None
    statement_period_start: Optional[datetime] = None
    statement_period_end: Optional[datetime] = None
    
    def __str__(self) -> str:
        return (
            f"Statement ({self.issuer or 'Unknown'}):\n"
            f"  Statement Date: {self.statement_date.strftime('%Y-%m-%d')}\n"
            f"  Due Date: {self.due_date.strftime('%Y-%m-%d')}\n"
            f"  Total Amount Due: ${self.total_amount_due:.2f}\n"
            f"  Minimum Payment: ${self.minimum_payment:.2f}\n"
            f"  Transactions: {len(self.transactions)}"
        )
