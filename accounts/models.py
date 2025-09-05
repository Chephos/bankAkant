from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

from utils.constants import BaseModel

from . import choices
from banks import models as bank_models


class Account(BaseModel):
    number = models.CharField(max_length=10, unique=True)
    type = models.CharField(choices=choices.AccountType.choices, max_length=20)
    balance = models.BigIntegerField(default=0)
    customer_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    customer_id = models.PositiveBigIntegerField()
    customer = GenericForeignKey("customer_type", "customer_id")
    currency = models.CharField(
        max_length=3, default=choices.Currency.NGN, choices=choices.Currency.choices
    )
    bank = models.ForeignKey(
        bank_models.Bank, on_delete=models.CASCADE, related_name="accounts"
    )
    transaction_pin = models.CharField(max_length=6, blank=True, null=True)

    def __str__(self):
        return f"{self.number} - {self.customer}"

    class Meta:
        unique_together = ["customer_type", "customer_id", "type", "bank"]
        indexes = [
            models.Index(fields=["customer_type", "customer_id"]),
        ]


class Transaction(BaseModel):
    amount = models.PositiveBigIntegerField()
    type = models.CharField(max_length=10, choices=choices.TransactionType.choices)
    remark = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    category = models.CharField(
        max_length=100, choices=choices.TransactionCategory.choices
    )
    mode = models.CharField(max_length=20, choices=choices.TransactionMode.choices)
    status = models.CharField(
        max_length=20,
        choices=choices.TransactionStatus.choices,
        default=choices.TransactionStatus.pending,
    )
    account = models.ForeignKey(
        Account, on_delete=models.CASCADE, related_name="transactions"
    )
    reference = models.CharField(max_length=100)
    currency = models.CharField(
        max_length=3, default=choices.Currency.NGN, choices=choices.Currency.choices
    )
    recipient_details = models.JSONField(blank=True, null=True)
    sender_details = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.account} - {self.type} - {self.amount}"