import uuid
import random


def generate_transaction_reference():
    return str(uuid.uuid4()).replace("-", "").upper()[:12]


def convert_amount_to_subunits(amount):

    return amount * 100


def generate_account_number(length=10):

    return "".join([str(random.randint(0, 9)) for _ in range(length)])
