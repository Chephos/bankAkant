import uuid

from django.db import transaction

from . import models, choices, helpers
from banks import workers as bank_workers


class Account:

    @staticmethod
    def create_unique_account_number() -> str:
        while True:
            account_number = helpers.generate_account_number()
            if not models.Account.objects.filter(number=account_number).exists():
                return account_number

    @classmethod
    def create_account_for_customer(cls, customer):
        system_bank = bank_workers.Bank.get_system_bank()
        account_number = cls.create_unique_account_number()
        account = models.Account.objects.create(
            number=account_number,
            type=choices.AccountType.savings,
            customer=customer,
            bank=system_bank,
        )
        return account

    @staticmethod
    def get_account_by_public_id(public_id: uuid.uuid4) -> models.Account:
        account = models.Account.objects.filter(public_id=public_id).first()
        if not account:
            raise ValueError("Account not found")
        return account

    @staticmethod
    def get_account_by_number(account_number: str) -> models.Account:
        account = models.Account.objects.filter(number=account_number).first()
        if not account:
            raise ValueError("Account not found")
        return account

    @staticmethod
    def get_account_for_bank(account_number: str, bank_code: str) -> models.Account:
        account = models.Account.objects.filter(
            number=account_number, bank__code=bank_code
        ).first()
        if not account:
            raise ValueError("Account not found")
        return account

    @staticmethod
    def get_all_accounts():
        return models.Account.objects.all()

    @staticmethod
    def credit_account(account: models.Account, amount: int):
        account.balance += amount
        account.save()
        return account

    @staticmethod
    def debit_account(account: models.Account, amount: int):
        if account.balance < amount:
            raise ValueError("Insufficient funds")
        account.balance -= amount
        account.save()
        return account

    @classmethod
    def deposit_to_bank_account(
        cls,
        account: models.Account,
        amount: int,
        sender_details: dict,
        mode,
        remark,
        reference=None,
    ):
        if not reference:
            reference = helpers.generate_transaction_reference()

        with transaction.atomic():
            cls.credit_account(account, amount)
            credit_transaction = Transaction.create_credit_transaction(
                account=account,
                amount=amount,
                category=choices.TransactionCategory.deposit,
                mode=mode,
                reference=reference,
                currency=account.currency,
                sender_details=sender_details,
                remark=remark,
                description="Deposit to bank account",
            )

        return credit_transaction

    @classmethod
    def withdraw_from_bank_account(
        cls,
        account: models.Account,
        amount,
        mode,
        category,
        reference=None,
        remark="",
        recipient_details=None,
    ):
        if not reference:
            reference = helpers.generate_transaction_reference()
        if category == choices.TransactionCategory.transfer:
            remark = remark
            description = "Outward transfer from bank account"
        else:
            remark = f"{mode} Withdrawal from bank account"
            description = "Withdrawal from bank account"
        with transaction.atomic():
            cls.debit_account(account, amount)
            debit_transaction = Transaction.create_debit_transaction(
                account=account,
                amount=amount,
                category=category,
                mode=mode,
                reference=reference,
                currency=account.currency,
                remark=remark,
                description=description,
                recipient_details=recipient_details,
            )

        return debit_transaction

    @classmethod
    def transfer_to_bank_account(
        cls,
        sender_account: models.Account,
        amount,
        recipient_details,
        mode,
        remark="",
    ):
        reference = helpers.generate_transaction_reference()
        with transaction.atomic():
            debit_transaction = cls.withdraw_from_bank_account(
                account=sender_account,
                amount=amount,
                mode=mode,
                category=choices.TransactionCategory.transfer,
                remark=remark,
                reference=reference,
                recipient_details=recipient_details,
            )
            if debit_transaction.account.bank.code == recipient_details["bank_code"]:
                recipient_account = cls.get_account_by_number(
                    recipient_details["account_number"]
                )
                cls.deposit_to_bank_account(
                    account=recipient_account,
                    amount=amount,
                    sender_details={
                        "account_number": sender_account.number,
                        "bank_code": sender_account.bank.code,
                        "name": str(sender_account.customer),
                        "bank_name": sender_account.bank.name,
                    },
                    mode=mode,
                    remark=remark,
                    reference=reference,
                )
            else:
                pass  # TODO: Here, we would integrate with an external payment processor to handle the transfer.
            return debit_transaction

    @classmethod
    def is_sending_to_self(
        cls,
        sender_account: models.Account,
        recipient_account_number,
        recipient_bank_code,
    ):
        recipient_account = cls.get_account_for_bank(
            account_number=recipient_account_number,
            bank_code=recipient_bank_code,
        )
        return sender_account == recipient_account


class Transaction:

    @staticmethod
    def create_transaction(
        account: models.Account,
        amount: int,
        type: str,
        category: str,
        mode: str,
        status: str,
        reference: str,
        currency: str,
        recipient_details: dict = None,
        sender_details: dict = None,
        remark: str = None,
        description: str = None,
    ) -> models.Transaction:
        transaction = models.Transaction.objects.create(
            account=account,
            amount=amount,
            type=type,
            category=category,
            mode=mode,
            status=status,
            reference=reference,
            currency=currency,
            recipient_details=recipient_details,
            sender_details=sender_details,
            remark=remark,
            description=description,
        )
        return transaction

    @classmethod
    def create_credit_transaction(
        cls,
        account: models.Account,
        amount: int,
        category: str,
        mode: str,
        reference: str,
        currency: str,
        recipient_details: dict = None,
        sender_details: dict = None,
        remark: str = None,
        description: str = None,
    ) -> models.Transaction:
        return cls.create_transaction(
            account=account,
            amount=amount,
            type=choices.TransactionType.credit,
            category=category,
            mode=mode,
            status=choices.TransactionStatus.completed,
            reference=reference,
            currency=currency,
            recipient_details=recipient_details,
            sender_details=sender_details,
            remark=remark,
            description=description,
        )

    @classmethod
    def create_debit_transaction(
        cls,
        account: models.Account,
        amount: int,
        category: str,
        mode: str,
        reference: str,
        currency: str,
        recipient_details: dict = None,
        sender_details: dict = None,
        remark: str = None,
        description: str = None,
    ) -> models.Transaction:
        return cls.create_transaction(
            account=account,
            amount=amount,
            type=choices.TransactionType.debit,
            category=category,
            mode=mode,
            status=choices.TransactionStatus.completed,
            reference=reference,
            currency=currency,
            recipient_details=recipient_details,
            sender_details=sender_details,
            remark=remark,
            description=description,
        )


class Webhook:
    @staticmethod
    def process_deposit_event(data):
        account = Account.get_account_for_bank(
            data["recipient_details"]["account_number"],
            data["recipient_details"]["bank_code"],
        )
        Account.deposit_to_bank_account(
            account=account,
            amount=data["amount"],  # in subunits
            sender_details=data["sender_details"],
            mode=data["mode"],
            remark=data.get("remark", ""),
            reference=data["reference"],
        )
