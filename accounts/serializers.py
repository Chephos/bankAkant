from os import read
from rest_framework import serializers

from . import choices, helpers
from customer import serializers as customer_serializers


class Bank(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    code = serializers.CharField(max_length=10)


class AccountDetail(serializers.Serializer):
    public_id = serializers.UUIDField(read_only=True)
    number = serializers.CharField(max_length=20, read_only=True)
    type = serializers.CharField(max_length=20, read_only=True)
    balance = serializers.IntegerField(read_only=True)
    currency = serializers.CharField(max_length=3, read_only=True)
    bank = Bank()
    customer = customer_serializers.GenericCustomerField(read_only=True)


class AccountList(serializers.Serializer):
    public_id = serializers.UUIDField(read_only=True)
    number = serializers.CharField(max_length=20, read_only=True)
    type = serializers.CharField(max_length=20, read_only=True)
    balance = serializers.IntegerField(read_only=True)
    currency = serializers.CharField(max_length=3, read_only=True)


class CounterParty(serializers.Serializer):
    account_number = serializers.CharField(max_length=10)
    bank_code = serializers.CharField(max_length=10)
    name = serializers.CharField(max_length=255)
    bank_name = serializers.CharField(max_length=255)


class BaseTransaction(serializers.Serializer):
    amount = serializers.IntegerField()
    mode = serializers.ChoiceField(
        choices=choices.TransactionMode.choices,
        default=choices.TransactionMode.in_person_payment,
    )

    def validate_amount(self, value):
        if value <= 99:
            raise serializers.ValidationError("Amount must be a minimum of 100")

        return helpers.convert_amount_to_subunits(value)


class Deposit(BaseTransaction):
    remark = serializers.CharField(max_length=255, required=False, allow_blank=True)
    sender_details = CounterParty()


class Withdraw(BaseTransaction): ...


class Transfer(BaseTransaction):
    mode = None
    remark = serializers.CharField(max_length=255, required=False, allow_blank=True)
    recipient_details = CounterParty()


class WebhookEvent(serializers.Serializer):
    event = serializers.CharField(max_length=100)
    data = serializers.DictField()
