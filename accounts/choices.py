from django.db import models


class AccountType(models.TextChoices):
    savings = "savings", "savings"
    current = "current", "current"


class Currency(models.TextChoices):
    NGN = "NGN", "Nigerian Naira"
    USD = "USD", "US Dollar"
    EUR = "EUR", "Euro"


class TransactionType(models.TextChoices):
    credit = "credit", "credit"
    debit = "debit", "debit"


class TransactionCategory(models.TextChoices):
    transfer = "transfer", "transfer"
    deposit = "deposit", "deposit"
    withdrawal = "withdrawal", "withdrawal"

class TransactionMode(models.TextChoices):
    online = "online", "online"
    in_person_payment = "in_person_payment", "in_person_payment"
    atm = "atm", "atm"

class TransactionStatus(models.TextChoices):
    pending = "pending", "pending"
    completed = "completed", "completed"
    reversed = "reversed", "reversed"
    failed = "failed", "failed"
